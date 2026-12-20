"""Ponto de entrada do aplicativo do macOS."""
import sys

if __name__ == "__main__":
    if "--permissao" in sys.argv:  # consulta rápida, sem abrir a interface
        from gcp_capture_studio.platform import macnative

        sys.exit(macnative.permission(int(sys.argv[sys.argv.index("--permissao") + 1])))
    from gcp_capture_studio.app import main

    sys.exit(main())
