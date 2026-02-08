from pathlib import Path
from urllib.parse import urlparse
import click
import os
from kawaii.scripts.group import OrderedGroup
from kawaii.build.env import get_envvars
from kawaii.vscode import vscode_settings

import toml
from .init_project import init
from .build import build_deps
from .config import additional_validation, set_environment
from .build.buildsystem import  available_buildsystems, execute_buildsystem, run_build_command
from .build.build import build_one
from .build.collections import get_packages, get_source_package
from .config import additional_validation
from . import config 
from .build.project import UnitializedRootProject, AndroidConfig
@click.group(cls=OrderedGroup, invoke_without_command=True)
@click.option("--arch", default="arm64-v8a", help="The architechture, supports")
@click.option("--verbose", "-v", is_flag=True, help="Enable verbose logging")
@click.option("--reconfigure", "-r", is_flag=True, help="Reconfigure all build files from scratch")
@click.pass_context
def cli(ctx, arch, verbose, reconfigure):
    # Enables the --verbose and/or --reconfigure flags if KAWAII_RECONFIGURE=1 and/or KAWAII_VERBOSE=1 is given.
    set_environment(verbose, reconfigure)
    if os.environ.get("KAWAII_INTERNAL_ENVIRONMENT") != "1" or ctx.invoked_subcommand is None:
        # default command: builds the current application
        project = get_source_package(Path.cwd(), arch)
    
        config = additional_validation(project)
        if config.id is None:
            cargo_manifest = Path.cwd().joinpath("Cargo.toml")
            if cargo_manifest.exists():
                
                # sees whether the current project is an application
                manifest = toml.loads(open(cargo_manifest).read())
                # sets the app-id from the Cargo.toml manifest
                config.id = manifest["package"]["metadata"]["android"]["package"]
       
        # creates a new package list
        packages = list()
        for collection in config.collections:
            url = urlparse(collection)
            if url.scheme != "file":
                click.echo("Needs to be  file://")
                exit(1)
            path = Path(url.hostname + url.path)
            collection_config = toml.loads(open(path.joinpath("kawaii.toml")).read())
            packages.extend( get_packages(collection_config, str(path), arch, config.id, config))
        print("environ", os.environ.get("KAWAII_INTERNAL_ENVIRONMENT"))
        build_one(project, packages, arch, config)
        
    pass


#cli.add_command(init)
#cli.add_command(build_deps)
#cli.add_command(vscode_settings)
@cli.command(help="Debug internal environment variables ")
@click.option("--arch", default="arm64-v8a", help="The architechture, supports")
def debug(arch):
    project = get_source_package(Path.cwd(), arch)
    
    config = additional_validation(project)
    if config.id is None:
        cargo_manifest = Path.cwd().joinpath("Cargo.toml")
        if cargo_manifest.exists():
                
            # sees whether the current project is an application
            manifest = toml.loads(open(cargo_manifest).read())
            # sets the app-id from the Cargo.toml manifest
            config.id = manifest["package"]["metadata"]["android"]["package"]
       
    (env, cwd) = get_envvars("", arch, project)
    print("ENV:")
    for key, val in env.items():
        if isinstance(val, dict):
            for key, val in val.items():
                click.echo(f"    - {click.style(key, fg='blue')}: {val}")
        else:     
            click.echo(f" {click.style(key, fg='green')}: {val}")

    click.echo(f"\n{click.style("CWD", fg="green")}: {cwd}")


@click.group()
def buildsystems():
    pass


for buildsystem in available_buildsystems:
    indentname = buildsystem.replace("-", "_")
    exec(
        f"""@click.command(buildsystem, context_settings=dict(
        ignore_unknown_options=True
        ),
        help="Run {buildsystem} with Kawaii configurations")
@click.argument("config_args", nargs=-1, type=click.UNPROCESSED)
def execute_{indentname}(config_args):
    arch = os.environ.get("ANDROID_ABI") or "arm64-v8a"
    # default command: builds the current application
    project = get_source_package(Path(os.environ.get("KAWAII_ROOT")) or Path.cwd(), arch)
    
    config = additional_validation(project)
    execute_buildsystem("{buildsystem}", os.environ.get("ANDROID_ABI") or "arm64-v8a", config, args=config_args)
    
cli.add_command(execute_{indentname})
    """
    )

@click.command(help="Run {buildsystem} with Kawaii configurations", context_settings=dict(
    ignore_unknown_options=True,
    allow_extra_args=True,
))
@click.option("--cwd", default=os.getcwd(), help="The working directory to be used")
@click.argument("config_args", nargs=-1, type=click.UNPROCESSED)
def exec(cwd, config_args):
    if len(config_args) < 1:
        click.echo("Command required")
        exit(1)
    arch = os.environ.get("ANDROID_ABI") or "arm64-v8a"
    # default command: builds the current application
    project = get_source_package(Path.cwd(), arch)
    
    config = additional_validation(project)
    if config.id is None:
        cargo_manifest = Path.cwd().joinpath("Cargo.toml")
        if cargo_manifest.exists():
             
            # sees whether the current project is an application
            manifest = toml.loads(open(cargo_manifest).read())
            # sets the app-id from the Cargo.toml manifest
            config.id = manifest["package"]["metadata"]["android"]["package"]
       
    run_build_command([config_args], arch, additional_validation(project), cwd=cwd)

cli.add_command(exec)
    