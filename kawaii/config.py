from platform import AndroidVer
from typing import Optional
import click 
from pathlib import Path
import os
from os import path

from kawaii.build.project import AndroidConfig, UnitializedProject

def additional_validation(config: UnitializedProject):
    abort = False
    if config.android.sdk_root is None:
        sdk_root = os.environ.get("ANDROID_HOME") if os.environ.get("ANDROID_HOME") else os.environ.get("ANDROID_SDK_ROOT") if os.environ.get("ANDROID_SDK_ROOT") else None
        if sdk_root is not None:
            config.android.sdk_root = sdk_root
        else:
            print("Error: The Android SDK root location is not provided. Please provide a valid path to your SDK installation by providing it through either your Kawaii file or an environment variable.")
            print()
            print("If you would like to provide the path through your Kawaii file, then add as follows:")
            print("[android]")
            print("sdk_root = \"Your path goes here.\"")
            print()
            print("If you would like to provide the path through an environmental variable, then you should set either the ANDROID_HOME or the ANDROID_SDK_ROOT environmental variable to your installation path. ")
            print("ANDROID_SDK_ROOT=\"Your path goes here\" kawaii"),
            print()
            abort = True

    if config.android.sdk is None:
        sdk_ver =  os.environ.get("ANDROID_PLATFORM").removeprefix("android-") if os.environ.get("ANDROID_PLATFORM") else None
        if sdk_ver is not None:
            config.android.sdk = sdk_ver
        else:
            print("Error: The target Android SDK version is not provided. Please provide the target version by providing it through either your Kawaii file or the ANDROID_PLATFORM environent variable.")
            print()
            print("If you would like to provide the path through your Kawaii file, then add as follows:")
            print("[android]")
            print("sdk = 29 # change this to your target version")
            print()
            print("If you would like to provide the path through the ANDROID_PLATFORM environmental variable, then add the variable as follows:")
            print("ANDROID_PLATFORM=29 kawaii"),
            print()
            abort = True
    config.android.ndk_root = Path(config.android.ndk_root) if config.android.ndk_root is not None else Path(os.environ.get("ANDROID_NDK_ROOT")) if os.environ.get("ANDROID_NDK_ROOT") is not None else None

    if config.android.ndk_root is None:
            ndk_ver = os.environ.get("NDK_VERSION") if os.environ.get("NDK_VERSION") else config.android.ndk
            config.android.ndk_root = get_absolute_ndk(ndk_ver, Path(sdk_root))
 
            if ndk_ver is None:
                print("Error: The target Android NDK path and version is not provided. Please provide either of them by providing it through either your Kawaii file or an environment variable.")
                print()
                print("If you would like to provide the path or version through your Kawaii file, then add it as follows:")
                print("[android]")
                print("ndk_root = \"Your path goes here\" #, or ")
                print("ndk = 29 # change this to your target version")
                print()
                print("If you would like to provide the path or version through an environmental variable, then you should set the ANDROID_NDK_ROOT or the NDK_VERSION environmental variable, respectively, to your installation path. ")
                print("ANDROID_NDK_ROOT=\"Your path goes here.\" kawaii #, or")
                print("NDK_VERSION=23 kawaii # Kawaii will look for an NDK folder located in your SDK root location that matches this version.")
                print()
                print("If you opt to provide the NDK root path instead, Kawaii will just use this path instead of using the SDK location and the NDK version to get the root path.")
                abort = True
     
    if abort is True: 
            exit(1)

    return config


def set_environment(v, r):
    if v:
        os.environ["KAWAII_VERBOSE"] = "1"
    if r:
        os.environ["KAWAII_RECONFIGURE"] = "1"

    


def get_absolute_ndk(version: str, sdk_path: Path):
    path = sdk_path.joinpath("ndk")
    versions = list(path.glob(version))
    if len(version.split(".")) < 3:
        versions.extend(path.glob(version + ".*"))
    versions = list(set(versions))
    if len(versions) > 1:
        click.echo(f"Error: There are more than one NDK version installed that matches the {version} glob")
        exit(1)
    elif len(versions) == 0:
        click.echo(f"No versions")
        exit(1)

    return Path(sdk_path, "ndk", versions[0].name)