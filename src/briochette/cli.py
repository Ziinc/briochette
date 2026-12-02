"""The ``briochette`` command."""

import argparse
import sys
from pathlib import Path


DEFAULT_BUNDLES = {"linux": ["appimage", "deb"], "darwin": ["dmg"], "win32": ["nsis"]}


def main(argv=None):
    parser = argparse.ArgumentParser(prog="briochette")
    commands = parser.add_subparsers(dest="command", required=True)
    build = commands.add_parser("build", help="build the app for a desktop or a phone")
    build.add_argument("--target", choices=["desktop", "android", "ios"], required=True)
    build.add_argument("--bundles", default="", help="desktop: deb,appimage / dmg / msi,nsis (default: this OS's)")
    build.add_argument("--host-binary", type=Path, help="desktop: a host to ship instead of briochette's prebuilt one")
    build.add_argument("--abi", choices=["x86_64", "arm64"], default="arm64", help="Android ABI")
    build.add_argument("--ios", choices=["sim", "device"], default="device", help="iOS simulator or device")
    build.add_argument("--release", action="store_true", help="Android: a signed release build")
    build.add_argument("--project", type=Path, default=Path.cwd(), help="the app's project (pyproject.toml)")
    build.add_argument("--host", type=Path, help="phones: briochette's host crate (host/briochette_host)")
    build.add_argument("--out", type=Path, default=Path("dist"))
    build.add_argument("--levain-pack", default="levain-pack")
    generate = commands.add_parser("components", help="generate widgets and stubs for a native component set")
    source = generate.add_mutually_exclusive_group(required=True)
    source.add_argument("--manifest", type=Path, help="a manifest, as `briochette_host --manifest <set>` prints it")
    source.add_argument("--host-binary", type=Path, help="a host to ask for the set's manifest")
    generate.add_argument("--set", default="gpui-kit", help="with --host-binary: the set")
    generate.add_argument("--out", type=Path, required=True, help="where the module and its .pyi go")
    args = parser.parse_args(argv)

    if args.command == "components":
        import json
        import subprocess

        from briochette import components

        if args.manifest:
            text = args.manifest.read_text()
        else:
            text = subprocess.run([str(args.host_binary), "--manifest", args.set], check=True,
                                  capture_output=True, text=True).stdout
        manifest = json.loads(text)
        module, stub = components.generate(manifest)
        name = components.module_name(manifest["set"])
        args.out.mkdir(parents=True, exist_ok=True)
        (args.out / f"{name}.py").write_text(module)
        (args.out / f"{name}.pyi").write_text(stub)
        (args.out / f"{manifest['set']}.json").write_text(text)
        print(f"generated {args.out / name}.py and .pyi for {manifest['set']} ({manifest['hash']})")
        return 0

    from briochette import build as builder

    if args.target == "desktop":
        bundles = [b for b in args.bundles.split(",") if b] or DEFAULT_BUNDLES.get(sys.platform, ["appimage"])
        product = builder.desktop(args.project, args.out, bundles, host=args.host_binary, levain_pack=args.levain_pack)
        print(f"built {product / 'bundle'}")
        return 0
    if args.host is None:
        parser.error("--host (briochette's host crate) is needed for phones")
    if args.target == "android":
        product = builder.android(
            args.project, args.abi, args.host, args.out, levain_pack=args.levain_pack, release=args.release
        )
    else:
        product = builder.ios(args.project, args.ios, args.host, args.out, levain_pack=args.levain_pack)
    print(f"built {product}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
