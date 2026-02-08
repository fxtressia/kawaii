import os

from kawaii.build.project import HalfInitedProject
from .build_files import init_meson_crossfile
from .buildsystem import execute_buildsystem
from os import path
from pathlib import Path
from urllib.parse import urlparse
import click
from .lookup_deps import lookup_deps_project
from .buildsystem import run_build_command

from ast import Tuple
from graphlib import TopologicalSorter
from typing import List
from urllib.parse import urlparse
from .buildsystem import execute_buildsystem
import click
import asyncio
from os import path, listdir
from pathlib import Path
import toml
from pydantic import TypeAdapter
from dirhash import dirhash
from .project import FullyInitedProject, UnitializedProject, packages_folder
from .buildsystem import run_build_command
from .download import download_all_sources
from .topological_sorting import sort_deps
def build_all(projects: dict[str,FullyInitedProject], arch: str, main_config):

    sorter: TopologicalSorter = sort_deps(list(projects.values()))
    order = list(sorter.static_order())

    init_meson_crossfile(arch, main_config)
    
    click.echo(
    click.style(" START BUILDING ", bg="green", fg="white")
    + "".join(map(lambda project: f"\n  - {project}", order))
    + "\n"
    )
    for project in order: 
        project = projects[project]
        
        _build_one(project, arch, main_config)
    packages_folder_dir = packages_folder(arch, main_config)
    with click.progressbar(Path(packages_folder_dir).glob("*.so"), label="Removing old symbolic links") as progressbar:
        for libpath in progressbar:
            libpath.unlink()
    
    with click.progressbar(Path(packages_folder_dir).glob("**/*.so"), label="Installing symbolic links to the packages folder") as progressbar:
        for libpath in progressbar:
            dist_path = Path(packages_folder_dir, libpath.name)
            dist_path.symlink_to(libpath)
    click.echo(f"{click.style(" Done! ", bg="green", fg="white")} All packages are compiled and installed to {packages_folder_dir}")

def build_one(project: UnitializedProject, all_projects: List[UnitializedProject], arch, main_config):
    
    list_of_projects_to_build = lookup_deps_project(project, all_projects)
    project.deps = list(list_of_projects_to_build)
    # list_of_projects_to_build[project.name] = TypeAdapter(HalfInitedProject).validate_python({
                  
    #                **project.__dict__,
    #                "arch": arch, 
    #                "category": "super",
    #                "path": os.getcwd(),
    #                "deps": project.deps or [],
    #                })
    
    build_all(list_of_projects_to_build, arch,  main_config)

def _build_one(project: FullyInitedProject,  arch, main_config):   
    folder_path = project.path.parent
    for source in project.sources:
        url = urlparse(project.sources[source]["url"])
        relative_path = url.netloc + url.path
        source_path = project.path.parent.joinpath(relative_path).resolve()
        folder_path = folder_path.joinpath(source_path if url.scheme == "file" else source)
        script_path = path.join(folder_path, source, "kawaii-build.sh")

    packages_folder_dir = packages_folder(arch, project)
    md5hash = dirhash(folder_path, 'md5')
    prefix = Path(packages_folder_dir).joinpath(path.basename(folder_path))
    hashfile = prefix.joinpath(".kawaii-hash")
    if os.environ.get("REBUILD_ALL") == "1":
        click.echo("REBUILD_ALL enabled")
    elif hashfile.exists():
        content = hashfile.read_text()
        is_same = content == md5hash
        click.echo(f"Hash for {folder_path} and {hashfile} (is_same={is_same}): {md5hash} vs {content}")
        if is_same:
            click.echo(click.style(" Skipping ", bg="green", fg="white") + " " + project.id)
            return
    else:
        click.echo(f"Hash file does not exist inside {prefix}.")

    click.echo(click.style(" Building ", bg="green", fg="white") + " " + project.id)
    
    steps =  project.sources[source].get("steps")

    if steps:
        run_build_command(steps, arch, main_config, cwd=folder_path)
    elif path.exists(script_path):
        run_build_command([script_path], arch, main_config, cwd=folder_path)
        
    else:
        if path.exists(path.join(folder_path, "meson.build")):
            buildsystem = "meson"
        elif path.exists(path.join(folder_path, "CMakeLists.txt")):
            buildsystem = "cmake"
        elif path.exists(path.join(folder_path, "autogen.sh")):
            buildsystem = "autotools"
        else:
            click.echo(
        f"Error: The {folder_path} does not have a kawaii-build.sh file and we can't automatically decide the build system to use",
        err=True,
            )
            exit(1)
        
        execute_buildsystem(buildsystem, arch, main_config, cwd=folder_path)
    md5hash = dirhash(folder_path, 'md5')
    with open(hashfile, "w", encoding="utf-8") as f:
        f.write(md5hash)
        click.echo(f"Successfully written hash for {folder_path}.")
        