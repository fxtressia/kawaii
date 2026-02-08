import os
from typing_extensions import Self

from serde import serde
from typing import ClassVar, Type, Optional

from pathlib import Path
from typing import List, Optional
from kawaii.utils import top_level
from pydantic import ConfigDict
from pydantic.dataclasses import dataclass, Field

def packages_folder(arch, config):
    if os.environ.get("KAWAII_PACKAGES_FOLDER"):
        return Path(os.environ.get("KAWAII_PACKAGES_FOLDER"))
    path = Path(
        (config.install_path if hasattr(config, "install_path") else None) or Path(top_level).joinpath(".kawaii-libs")).joinpath(
        arch)
    
    if not path.exists():
        path.mkdir(parents=True)
    
    return path

@dataclass
class ProjectSource:
    name: str
    url: str 
    checksum: Optional[str] = None
    checksum_type: Optional[str] = None
    
@dataclass
class Module: 
    run: str

@dataclass
class AndroidConfig:
    sdk: Optional[str] = None
    ndk: Optional[str] = None
    sdk_root: Optional[str] = None
    ndk_root: Optional[Path | str] = None
    sdk_cmake_ver: str = None
# todo: rename this to UninitedProject
@dataclass(kw_only=True)
class UnitializedProject:
    name: Optional[str] = None
    deps: Optional[List[str]] = None
    sources: Optional[dict | List[ProjectSource]] = None

@dataclass(config=ConfigDict(extra='allow'), kw_only=True)  
class UnitializedRootProject(UnitializedProject):
    android: Optional[AndroidConfig] = None
    collections: Optional[List[str]] = None
    id: Optional[List[str]] = None
    install_path: Optional[str] = None
    

@dataclass(kw_only=True)
class HalfInitedProject(UnitializedProject):
    arch: str
    path: Path
    id: Optional[str] = None
 
    category: Optional[str] = None
    """ Path to the project's manifest: eg '~/wrap-packages/glib.kawaii' """

    """ The dependencies that """
    deps: List[str]
    
        
@dataclass
class FullyInitedProject(HalfInitedProject):
    deps: List[Self]
    
