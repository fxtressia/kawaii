from urllib.parse import urlparse
import click
from jinja2 import Environment, DictLoader, select_autoescape
from .project import HalfInitedProject, UnitializedProject, UnitializedRootProject, ProjectSource
import toml
from pydantic import TypeAdapter, ValidationError
from pathlib import Path
from os import listdir, path
from kawaii.build.env import get_envvars
from kawaii.utils import top_level
def get_packages(config, path, arch, app_id, main_config, **kwargs): 
    packages = list()
 
    for category in config["collection"]["collections"]:
        
        deps_folder = Path(path).joinpath(category)
     
        for file_path in deps_folder.iterdir():
            if file_path.is_file() and file_path.suffix == ".kawaii":
                config_str = open(file_path).read()
                env = Environment(
                    loader=DictLoader({file_path.name: config_str}),
                    autoescape=select_autoescape(),
                )
                manifest = env.get_template(file_path.name)
           
                (env, _,) = get_envvars("", arch, main_config, **kwargs)
                        

                config = toml.loads(manifest.render(env))
                
                
                try:
                    project = TypeAdapter(UnitializedProject).validate_python(config)
                    sources = list()
                    for key, val in project.sources.items():
                        sources.append(TypeAdapter(ProjectSource).validate_python({
                            **val,
                            "name": key
                        }))
                except ValidationError as e:
                    print("It might be that your Kawaii file is invalid.")
                    print("We found " + str(e.error_count()) + " error(s) in this file.")
                    for error in e.errors():
                        print(error['msg'] + ": " + str(error['loc']) )
                        print("Context:", str(error.get("ctx")))
                        print(error['input'])
                    exit(1)
                if project.name is None:
                    project.name = file_path.name.removesuffix(".kawaii")              
                
                packages.append(TypeAdapter(HalfInitedProject).validate_python({
                  
                    **project.__dict__,
                      "id": f"{category}/{project.name}",
                    "arch": arch, 
                    "category": category,
                    "path": file_path,
                    "deps": project.deps or [],
                    }))
                
                



    return packages


def get_source_package(path: Path, arch: str) -> UnitializedRootProject:
    config_file = path.joinpath("build.kawaii")    
    if not config_file.exists():
        click.echo("build.kawaii does not exist. Try running in a Kawaii project.")
        exit(1)
    if not config_file.is_file():  
        click.echo(f"{str(config_file)} is not a regular file. Please make sure it is not a directory or anything other than a regular text file.")  
        exit(1)

    config = toml.load(open(config_file))
 
    try:
        return TypeAdapter(UnitializedRootProject).validate_python(config)
    except ValidationError as e:
        print("It might be that your Kawaii file is invalid.")
        print("We found " + str(e.error_count()) + " error(s) in this file.")
        for error in e.errors():
            print(error['msg'] + ": " + str(error['loc']) )
            print("Context:", str(error.get("ctx")))
            print(error['input'])
        exit(1)



def get_remote_collections(config):
    for remote in config["remote"].keys():
        url = urlparse(config["remote"][remote])

        if url["scheme"] != "file":
            click.echo("At the moment, non-local sources are not supported!!")
            exit(1)
        


#  if "sources" in project_config:
# sources = project_config["sources"]
#                sources_location = path.join(deps_folder, ".sources")
 #               
  #              download_all_sources(sources, sources_location)
        #   else: 
           #     click.echo(f"Can't get the sources for {file_path}!!", err=True)
           #     exit(1)