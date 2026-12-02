fn main() {
    // GPUI embeds its own Windows manifest; a second one from Tauri fails
    // the link (CVT1100), as in levain's other hosts.
    tauri_build::try_build(
        tauri_build::Attributes::new()
            .windows_attributes(tauri_build::WindowsAttributes::new_without_app_manifest()),
    )
    .expect("tauri-build");

    // Where a bundled app's libpython is (`briochette build --target
    // desktop`): the .app's Frameworks on macOS, the AppImage's usr/lib on
    // Linux. Windows finds python3XX.dll beside the exe.
    match std::env::var("CARGO_CFG_TARGET_OS").as_deref() {
        Ok("macos") => {
            println!("cargo::rustc-link-arg-bins=-Wl,-rpath,@executable_path/../Frameworks");
        }
        Ok("linux") => {
            println!("cargo::rustc-link-arg-bins=-Wl,-rpath,$ORIGIN/../lib");
        }
        _ => {}
    }
}
