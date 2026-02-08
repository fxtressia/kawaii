from os import path
import os
from pathlib import Path
import click
from .project import UnitializedRootProject, packages_folder
from kawaii.utils import get_cpu_info, get_host_arch, get_host_os, show_top_level
def get_envvars(command, arch, config: UnitializedRootProject, **kwargs):

    cwd = kwargs.get("cwd") or os.getcwd()
    missing_config = False
    if not config.android:
        click.echo(f"Non Android builds are not supported at the moment!!", err=True)
        exit(1)



    packages_folder_dir = packages_folder(arch, config)
    
    prefix = Path(packages_folder_dir).joinpath(path.basename(cwd))

    if not prefix.exists():
        prefix.mkdir()
    pkgconfig_path = ":".join(
        map(lambda path: str(path), Path(packages_folder_dir).glob("**/pkgconfig"))
    )    

    android_toolchain = path.join(
        config.android.ndk_root,
        "toolchains",
        "llvm",
        "prebuilt",
        f"{get_host_os()}-{get_host_arch()}",
    )

    def toolchain_arch_script(script: str, arch):
        return path.join(
            android_toolchain,
            "bin",
            f"{get_cpu_info(arch)['triple']}{config.android.ndk.split(".")[0]}-{script}",
        )

    def toolchain_script(script: str):
        return path.join(android_toolchain, "bin", script)


    env = {
        "ANDROID_ABI": arch,
        "ANDROID_SDK_ROOT": config.android.sdk_root,
        "ANDROID_NDK_ROOT": config.android.ndk_root,
        "ANDROID_PLATFORM": "android-" + str(config.android.sdk),
        "PATH": os.environ.get("PATH"),
        "PREFIX": prefix,
        "TOOLCHAIN": android_toolchain,
        "PACKAGES_FOLDER": packages_folder_dir,
        "PKG_CONFIG_PATH": pkgconfig_path,
        #"PKG_CONFIG_SYSROOT_DIR": path.join(android_toolchain, "sysroot")
        "ABI_TRIPLE": get_cpu_info(arch)["triple"],
        "MESON_CROSSFILE": path.join(
                click.get_app_dir("kawaii-build"),
                f"meson-{arch}.ini",
            ),
            # Cross-compiling configuration for Autoconf based buildsystems
        "CC": toolchain_arch_script("clang", arch),
        "AR": toolchain_script("llvm-ar"),
        "AS": toolchain_arch_script("clang", arch),
        "CXX": toolchain_arch_script("clang++", arch),
        "LD": toolchain_script("ld"),
        "RANLIB": toolchain_script("llvm-ranlib"),
        "STRIP": toolchain_script("llvm-strip"),
        "KAWAII_PACKAGES_FOLDER": packages_folder_dir, 
        "KAWAII_VERBOSE": os.environ.get("KAWAII_VERBOSE"),
        "KAWAII_INTERNAL_ENVIRONMENT": "1",
        "KAWAII_ROOT": os.getcwd(),
        "CMAKE_BINARY": Path(config.android.sdk_root, "cmake", config.android.sdk_cmake_ver, "bin", "cmake"),
        "NINJA_BINARY": Path(config.android.sdk_root, "cmake", config.android.sdk_cmake_ver, "bin", "ninja")
    } if not os.environ.get("KAWAII_INTERNAL_ENVIRONMENT") == "1" else os.environ

    env = {
        "abi": arch,
        "android": config.android,
        "prefix": prefix,
        "toolchain": android_toolchain,
        "packages_folder": packages_folder_dir,
        "abi_triple": env["ABI_TRIPLE"],
        "env": env,
        "app_id": config.id
    }
    return (env, cwd )

