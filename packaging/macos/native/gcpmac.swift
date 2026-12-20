// Módulo nativo do GCP Capture Studio para macOS (Intel e Apple Silicon).
//
// - captura de tela e som do sistema pelo ScreenCaptureKit: recorte e conversão feitos pela GPU do
//   sistema, sem driver de áudio extra, e com as janelas do próprio programa fora do vídeo;
// - consulta e pedido das permissões do macOS;
// - comportamento das janelas flutuantes, lista de janelas e tradução de teclas pelo layout ativo.
//
// Interface em C, chamada por gcp_capture_studio/platform/macnative.py via ctypes.
import AppKit
import AVFoundation
import Carbon
import CoreMedia
import IOKit.hid
import ScreenCaptureKit

// MARK: - GStreamer (funções recebidas do programa, que já carregou a biblioteca)

private typealias BufNew = @convention(c) (UnsafeMutableRawPointer?, Int, UnsafeMutableRawPointer?) -> UnsafeMutableRawPointer?
private typealias BufFill = @convention(c) (UnsafeMutableRawPointer, Int, UnsafeRawPointer, Int) -> Int
private typealias Push = @convention(c) (UnsafeMutableRawPointer, UnsafeMutableRawPointer) -> Int32
private typealias BaseTime = @convention(c) (UnsafeMutableRawPointer) -> UInt64

private struct Gst {
    let new: BufNew, fill: BufFill, push: Push, base: BaseTime
    static let none = UInt64.max

    /// Carimba pts e duração no GstBuffer (estrutura pública e estável: pool @64, pts @72, dts @80, duração @88).
    func stamp(_ buf: UnsafeMutableRawPointer, _ pts: UInt64, _ dur: UInt64) {
        buf.storeBytes(of: pts, toByteOffset: 72, as: UInt64.self)
        buf.storeBytes(of: dur, toByteOffset: 88, as: UInt64.self)
    }
}

private var gst: Gst?

@_cdecl("gcp_bind_gst")
public func gcpBindGst(_ new: UnsafeMutableRawPointer, _ fill: UnsafeMutableRawPointer,
                       _ push: UnsafeMutableRawPointer, _ base: UnsafeMutableRawPointer) {
    gst = Gst(new: unsafeBitCast(new, to: BufNew.self), fill: unsafeBitCast(fill, to: BufFill.self),
              push: unsafeBitCast(push, to: Push.self), base: unsafeBitCast(base, to: BaseTime.self))
}

private func hostNow() -> UInt64 { nanos(CMClockGetTime(CMClockGetHostTimeClock())) }

private func nanos(_ t: CMTime) -> UInt64 {
    let n = CMTimeConvertScale(t, timescale: 1_000_000_000, method: .default)
    return n.isNumeric && n.value > 0 ? UInt64(n.value) : 0
}

// MARK: - Captura

@available(macOS 13.0, *)
private final class Capture: NSObject, SCStreamOutput, SCStreamDelegate {
    let display: CGDirectDisplayID, crop: CGRect, width: Int, height: Int, fps: Int
    let cursor: Bool
    let video: UnsafeMutableRawPointer, audio: UnsafeMutableRawPointer?
    var excluded: Set<CGWindowID>

    // tudo o que toca no GStreamer passa por esta fila; `stop` a esvazia antes de devolver o controle
    let queue = DispatchQueue(label: "gcp.captura", qos: .userInteractive)
    private let lock = NSLock()
    private var stream: SCStream?
    private var timer: DispatchSourceTimer?
    private var frame: CVPixelBuffer?
    private var lastIndex: Int64 = -1
    private var audioNext: UInt64 = 0
    private var stopped = false
    private var _state: Int32 = 0  // 0 iniciando · 1 gravando · 2 erro
    private var _error = ""
    private(set) var frames: Int64 = 0  // quadros recebidos do sistema

    init(display: CGDirectDisplayID, crop: CGRect, width: Int, height: Int, fps: Int, cursor: Bool,
         video: UnsafeMutableRawPointer, audio: UnsafeMutableRawPointer?, excluded: Set<CGWindowID>) {
        self.display = display; self.crop = crop; self.width = width; self.height = height; self.fps = fps
        self.cursor = cursor; self.video = video; self.audio = audio; self.excluded = excluded
    }

    var state: (Int32, String) { lock.lock(); defer { lock.unlock() }; return (_state, _error) }

    private func set(_ s: Int32, _ e: String = "") {
        lock.lock(); if _state != 2 { _state = s; _error = e }; lock.unlock()
    }

    func start() {
        SCShareableContent.getExcludingDesktopWindows(false, onScreenWindowsOnly: false) { content, error in
            self.queue.async { self.open(content, error) }
        }
    }

    private func filter(_ content: SCShareableContent) -> SCContentFilter? {
        guard let d = content.displays.first(where: { $0.displayID == display }) else { return nil }
        return SCContentFilter(display: d, excludingWindows: content.windows.filter { excluded.contains($0.windowID) })
    }

    private func open(_ content: SCShareableContent?, _ error: Error?) {
        if stopped { return }
        guard let content else { return set(2, error?.localizedDescription ?? "captura indisponível") }
        guard let f = filter(content) else { return set(2, "monitor não encontrado") }
        let c = SCStreamConfiguration()
        c.width = width; c.height = height
        c.sourceRect = crop
        c.scalesToFit = true
        c.pixelFormat = kCVPixelFormatType_32BGRA
        c.colorSpaceName = CGColorSpace.sRGB
        c.minimumFrameInterval = CMTime(value: 1, timescale: CMTimeScale(fps))
        c.queueDepth = 6
        c.showsCursor = cursor
        if audio != nil {
            c.capturesAudio = true
            c.sampleRate = 48000
            c.channelCount = 2
            c.excludesCurrentProcessAudio = true
        }
        let s = SCStream(filter: f, configuration: c, delegate: self)
        do {
            try s.addStreamOutput(self, type: .screen, sampleHandlerQueue: queue)
            if audio != nil { try s.addStreamOutput(self, type: .audio, sampleHandlerQueue: queue) }
        } catch { return set(2, error.localizedDescription) }
        stream = s
        s.startCapture { err in
            if let err { self.set(2, err.localizedDescription) } else { self.set(1) }
        }
        let t = DispatchSource.makeTimerSource(flags: .strict, queue: queue)
        t.schedule(deadline: .now(), repeating: 1.0 / Double(fps), leeway: .milliseconds(1))
        t.setEventHandler { [weak self] in self?.tick() }
        t.resume()
        timer = t
    }

    /// O sistema só entrega quadros quando a tela muda: aqui o último quadro é repetido em ritmo constante.
    private func tick() {
        guard !stopped, let gst, let px = frame else { return }
        let base = gst.base(video), now = hostNow()
        guard base > 0, now > base else { return }
        let run = now - base
        let index = Int64(run) * Int64(fps) / 1_000_000_000
        if index > lastIndex {
            lastIndex = index
            pushVideo(gst, px, UInt64(index) * 1_000_000_000 / UInt64(fps))
        }
        // sem nada tocando, o áudio pode não vir: o silêncio mantém a trilha (e o arquivo) andando
        if let audio, run > audioNext + 400_000_000 {
            let gap = min(run - audioNext - 200_000_000, 1_000_000_000)
            let count = Int(gap * 48 / 1_000_000)
            let zeros = [Float](repeating: 0, count: count * 2)
            zeros.withUnsafeBytes { pushAudio(gst, audio, $0, count, audioNext) }
        }
    }

    private func pushVideo(_ gst: Gst, _ px: CVPixelBuffer, _ pts: UInt64) {
        CVPixelBufferLockBaseAddress(px, .readOnly)
        defer { CVPixelBufferUnlockBaseAddress(px, .readOnly) }
        guard let src = CVPixelBufferGetBaseAddress(px), CVPixelBufferGetWidth(px) == width,
              CVPixelBufferGetHeight(px) == height, let buf = gst.new(nil, width * height * 4, nil) else { return }
        let stride = CVPixelBufferGetBytesPerRow(px), row = width * 4
        if stride == row {
            _ = gst.fill(buf, 0, src, row * height)
        } else {
            for y in 0..<height { _ = gst.fill(buf, y * row, src + y * stride, row) }
        }
        gst.stamp(buf, pts, 1_000_000_000 / UInt64(fps))
        _ = gst.push(video, buf)
    }

    private func pushAudio(_ gst: Gst, _ el: UnsafeMutableRawPointer, _ data: UnsafeRawBufferPointer, _ samples: Int, _ pts: UInt64) {
        guard samples > 0, let p = data.baseAddress, let buf = gst.new(nil, samples * 8, nil) else { return }
        _ = gst.fill(buf, 0, p, samples * 8)
        let dur = UInt64(samples) * 1_000_000 / 48
        gst.stamp(buf, pts, dur)
        audioNext = pts + dur
        _ = gst.push(el, buf)
    }

    func stream(_ stream: SCStream, didOutputSampleBuffer sb: CMSampleBuffer, of type: SCStreamOutputType) {
        guard !stopped, sb.isValid else { return }
        if type == .screen {
            if let px = CMSampleBufferGetImageBuffer(sb) { frame = px; frames += 1 }
            return
        }
        guard type == .audio, let audio, let gst else { return }
        let base = gst.base(audio), at = nanos(sb.presentationTimeStamp)
        guard base > 0, at > base else { return }
        try? sb.withAudioBufferList { list, _ in
            let n = sb.numSamples
            guard n > 0, list.count > 0 else { return }
            var out = [Float](repeating: 0, count: n * 2)
            for ch in 0..<2 {
                let planar = list.count > 1
                let b = list[planar ? ch : 0]
                let step = planar ? 1 : max(1, Int(b.mNumberChannels)), off = planar ? 0 : min(ch, step - 1)
                guard let p = b.mData?.assumingMemoryBound(to: Float.self), Int(b.mDataByteSize) >= n * step * 4 else { continue }
                for i in 0..<n { out[i * 2 + ch] = p[i * step + off] }
            }
            // sequência contínua; só realinha ao relógio se houver um salto real
            var pts = at - base
            let diff = pts > audioNext ? pts - audioNext : audioNext - pts
            if audioNext > 0 && diff < 60_000_000 { pts = audioNext }
            if pts < audioNext { return }
            out.withUnsafeBytes { pushAudio(gst, audio, $0, n, pts) }
        }
    }

    func stream(_ stream: SCStream, didStopWithError error: Error) { set(2, error.localizedDescription) }

    func exclude(_ ids: Set<CGWindowID>) {
        queue.async {
            self.excluded = ids
            SCShareableContent.getExcludingDesktopWindows(false, onScreenWindowsOnly: false) { content, _ in
                self.queue.async {
                    guard !self.stopped, let content, let f = self.filter(content) else { return }
                    self.stream?.updateContentFilter(f) { _ in }
                }
            }
        }
    }

    func stop() {
        queue.sync {
            stopped = true
            timer?.cancel(); timer = nil
            frame = nil
        }
        stream?.stopCapture { _ in }
        stream = nil
    }
}

private var current: AnyObject?

@_cdecl("gcp_capture_supported")
public func gcpCaptureSupported() -> Int32 { if #available(macOS 13.0, *) { return 1 }; return 0 }

@_cdecl("gcp_capture_start")
public func gcpCaptureStart(_ display: UInt32, _ x: Double, _ y: Double, _ w: Double, _ h: Double, _ outW: Int32, _ outH: Int32,
                            _ fps: Int32, _ cursor: Int32, _ video: UnsafeMutableRawPointer, _ audio: UnsafeMutableRawPointer?,
                            _ ids: UnsafePointer<UInt32>?, _ n: Int32) -> Int32 {
    guard #available(macOS 13.0, *), gst != nil else { return 0 }
    gcpCaptureStop()
    let c = Capture(display: display, crop: CGRect(x: x, y: y, width: w, height: h), width: Int(outW), height: Int(outH),
                    fps: max(1, Int(fps)), cursor: cursor != 0, video: video, audio: audio,
                    excluded: Set(UnsafeBufferPointer(start: ids, count: ids == nil ? 0 : Int(n))))
    current = c
    c.start()
    return 1
}

@_cdecl("gcp_capture_stop")
public func gcpCaptureStop() {
    if #available(macOS 13.0, *) { (current as? Capture)?.stop() }
    current = nil
}

@_cdecl("gcp_capture_exclude")
public func gcpCaptureExclude(_ ids: UnsafePointer<UInt32>?, _ n: Int32) {
    if #available(macOS 13.0, *) {
        (current as? Capture)?.exclude(Set(UnsafeBufferPointer(start: ids, count: ids == nil ? 0 : Int(n))))
    }
}

/// 0 iniciando · 1 gravando · 2 erro (texto em `out`)
@_cdecl("gcp_capture_state")
public func gcpCaptureState(_ out: UnsafeMutablePointer<CChar>, _ size: Int32) -> Int32 {
    guard #available(macOS 13.0, *), let c = current as? Capture else { return 0 }
    let (s, text) = c.state
    strlcpy(out, text, Int(size))
    return s
}

@_cdecl("gcp_capture_frames")
public func gcpCaptureFrames() -> Int64 {
    if #available(macOS 13.0, *) { return (current as? Capture)?.frames ?? 0 }
    return 0
}

// MARK: - Permissões (0 ainda não pedida · 1 negada · 2 concedida)

@_cdecl("gcp_permission")
public func gcpPermission(_ kind: Int32) -> Int32 {
    func media(_ t: AVMediaType) -> Int32 {
        switch AVCaptureDevice.authorizationStatus(for: t) {
        case .authorized: return 2
        case .notDetermined: return 0
        default: return 1
        }
    }
    switch kind {
    case 0: return CGPreflightScreenCaptureAccess() ? 2 : 0
    case 1: return media(.audio)
    case 2: return media(.video)
    default:
        switch IOHIDCheckAccess(kIOHIDRequestTypeListenEvent) {
        case kIOHIDAccessTypeGranted: return 2
        case kIOHIDAccessTypeDenied: return 1
        default: return 0
        }
    }
}

@_cdecl("gcp_permission_request")
public func gcpPermissionRequest(_ kind: Int32) {
    switch kind {
    case 0: _ = CGRequestScreenCaptureAccess()
    case 1: AVCaptureDevice.requestAccess(for: .audio) { _ in }
    case 2: AVCaptureDevice.requestAccess(for: .video) { _ in }
    default: _ = IOHIDRequestAccess(kIOHIDRequestTypeListenEvent)
    }
}

// MARK: - Janelas

private func window(_ view: UnsafeMutableRawPointer) -> NSWindow? {
    Unmanaged<NSView>.fromOpaque(view).takeUnretainedValue().window
}

@_cdecl("gcp_window_id")
public func gcpWindowId(_ view: UnsafeMutableRawPointer) -> UInt32 {
    UInt32(max(0, window(view)?.windowNumber ?? 0))
}

private var panelsReady = false

/// O macOS só mostra sobre um programa em tela cheia os painéis "não ativantes", e essa marca só vale se já
/// existir na criação da janela. O Qt não a usa; aqui ela é incluída nos painéis sem moldura que ele cria.
@_cdecl("gcp_panels_setup")
public func gcpPanelsSetup() -> Int32 {
    if panelsReady { return 1 }
    let sel = NSSelectorFromString("initWithContentRect:styleMask:backing:defer:screen:")
    guard let cls = NSClassFromString("QNSPanel"), let method = class_getInstanceMethod(cls, sel) else { return 0 }
    typealias Init = @convention(c) (UnsafeRawPointer, Selector, CGRect, UInt, UInt, Bool, UnsafeRawPointer?) -> UnsafeRawPointer?
    let original = unsafeBitCast(method_getImplementation(method), to: Init.self)
    let block: @convention(block) (UnsafeRawPointer, CGRect, UInt, UInt, Bool, UnsafeRawPointer?) -> UnsafeRawPointer? = { me, rect, mask, backing, later, screen in
        let titled = mask & NSWindow.StyleMask.titled.rawValue != 0
        return original(me, sel, rect, titled ? mask : mask | NSWindow.StyleMask.nonactivatingPanel.rawValue, backing, later, screen)
    }
    let imp = imp_implementationWithBlock(block)
    // se o método for herdado, acrescenta à classe do Qt em vez de alterar a do sistema
    if !class_addMethod(cls, sel, imp, method_getTypeEncoding(method)) { method_setImplementation(method, imp) }
    // o Qt redefine o estilo depois de criar (e a cada exibição), o que apagaria a marca
    let styleSel = NSSelectorFromString("setStyleMask:")
    if let styleMethod = class_getInstanceMethod(cls, styleSel) {
        typealias SetStyle = @convention(c) (UnsafeRawPointer, Selector, UInt) -> Void
        let setOriginal = unsafeBitCast(method_getImplementation(styleMethod), to: SetStyle.self)
        let setBlock: @convention(block) (UnsafeRawPointer, UInt) -> Void = { me, mask in
            let titled = mask & NSWindow.StyleMask.titled.rawValue != 0
            setOriginal(me, styleSel, titled ? mask : mask | NSWindow.StyleMask.nonactivatingPanel.rawValue)
        }
        let setImp = imp_implementationWithBlock(setBlock)
        if !class_addMethod(cls, styleSel, setImp, method_getTypeEncoding(styleMethod)) { method_setImplementation(styleMethod, setImp) }
    }
    panelsReady = true
    return 1
}

/// Janela flutuante: sempre visível (mesmo com outro programa em foco, em tela cheia e em qualquer mesa).
@_cdecl("gcp_window_float")
public func gcpWindowFloat(_ view: UnsafeMutableRawPointer, _ level: Int32, _ clickThrough: Int32) -> UInt32 {
    guard let w = window(view) else { return 0 }
    w.hidesOnDeactivate = false
    w.level = NSWindow.Level(rawValue: Int(CGWindowLevelForKey(.statusWindow)) + Int(level))
    w.collectionBehavior = [.canJoinAllSpaces, .fullScreenAuxiliary, .stationary, .ignoresCycle]
    w.animationBehavior = .none
    w.hasShadow = false
    w.ignoresMouseEvents = clickThrough != 0
    return UInt32(max(0, w.windowNumber))
}

private func listWindows() -> [[String: Any]] {
    let info = CGWindowListCopyWindowInfo([.optionOnScreenOnly, .excludeDesktopElements], kCGNullWindowID) as? [[String: Any]] ?? []
    let me = Int(getpid())
    return info.compactMap { w in
        guard (w[kCGWindowLayer as String] as? Int) == 0, (w[kCGWindowOwnerPID as String] as? Int) != me,
              (w[kCGWindowAlpha as String] as? Double ?? 1) > 0.05,
              let b = w[kCGWindowBounds as String] as? NSDictionary, let r = CGRect(dictionaryRepresentation: b),
              r.width >= 80, r.height >= 60 else { return nil }
        let app = w[kCGWindowOwnerName as String] as? String ?? ""
        return ["id": w[kCGWindowNumber as String] as? Int ?? 0, "pid": w[kCGWindowOwnerPID as String] as? Int ?? 0, "app": app,
                "title": w[kCGWindowName as String] as? String ?? app,
                "x": Int(r.minX), "y": Int(r.minY), "w": Int(r.width), "h": Int(r.height)]
    }
}

/// Janelas visíveis dos outros programas, da frente para o fundo, em JSON.
@_cdecl("gcp_windows")
public func gcpWindows(_ out: UnsafeMutablePointer<CChar>, _ size: Int32) -> Int32 {
    guard let data = try? JSONSerialization.data(withJSONObject: listWindows()), data.count < Int(size) else { return 0 }
    data.withUnsafeBytes { _ = memcpy(out, $0.baseAddress!, data.count) }
    out[data.count] = 0
    return Int32(data.count)
}

/// Devolve o foco ao programa que estava em uso antes de o gravador se esconder.
@_cdecl("gcp_focus_previous")
public func gcpFocusPrevious() {
    guard let pid = listWindows().first?["pid"] as? Int else { return }
    NSRunningApplication(processIdentifier: pid_t(pid))?.activate()
}

// MARK: - Teclado

private func translate(_ code: UInt16) -> UInt32 {
    guard let src = TISCopyCurrentKeyboardLayoutInputSource()?.takeRetainedValue(),
          let raw = TISGetInputSourceProperty(src, kTISPropertyUnicodeKeyLayoutData) else { return 0 }
    let data = Unmanaged<CFData>.fromOpaque(raw).takeUnretainedValue() as Data
    return data.withUnsafeBytes { p -> UInt32 in
        guard let layout = p.bindMemory(to: UCKeyboardLayout.self).baseAddress else { return 0 }
        var dead: UInt32 = 0, len = 0
        var chars = [UniChar](repeating: 0, count: 4)
        let st = UCKeyTranslate(layout, code, UInt16(kUCKeyActionDown), 0, UInt32(LMGetKbdType()),
                                OptionBits(kUCKeyTranslateNoDeadKeysMask), &dead, 4, &len, &chars)
        return st == noErr && len == 1 ? UInt32(chars[0]) : 0
    }
}

/// Caractere que a tecla produz, sem modificadores, no layout ativo (ABNT2, US, AZERTY…), ou 0.
@_cdecl("gcp_key_char")
public func gcpKeyChar(_ code: Int32) -> UInt32 { code >= 0 && code < 0x80 ? translate(UInt16(code)) : 0 }
