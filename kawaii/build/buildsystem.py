from os import environ 
from pathlib import Path
from traceback import print_tb

import click
from kawaii.build.project import UnitializedProject
from .env import get_envvars
from os import path
import subprocess
import sys


def run_build_command(commands: list[str|list[str]], arch, config: UnitializedProject, **kwargs):
    (env, cwd) = get_envvars("", arch, config, **kwargs)

    def excepthook(type, value, traceback):
        command_style = click.style(commands, fg="yellow")
        cwd_style = click.style(cwd, fg="yellow")
       
        error = click.style(" FATAL ERROR ", bg="red", fg="white")
        
        if environ.get("KAWAII_VERBOSE") == "1":
            envvar_style = " ".join([f" {click.style(key, fg='yellow')}=\"{value}\"" for key, value in env["env"].items()])
            env_style = "\n".join([f"  {click.style(key, fg='yellow')}= {value}" for key, value in env.items()])
            click.secho(" Command Information ", err=True, bg="bright_magenta", fg="black")
            click.echo(f"   Executed command: {command_style} ")
            click.echo(f"   Working directory: {cwd_style}")
            click.echo(f" Env: {envvar_style}")
            click.secho(f"Type: {type}\nValue: {value}  ")
            click.secho(" Traceback ", err=True, bg="bright_red", fg="black")
            print_tb(traceback)
            click.echo("")
            click.secho(" Debug information ", err=True, bg="blue", fg="bright_green")
            click.echo(env_style)
            click.echo(
            f"\n{error} {type} {value} \n{click.style(path.basename(cwd), fg='blue')} failed building\n",
            err=True,)

        click.echo(f"{error} {click.style(Path(cwd).name, fg='blue')} failed building")
    sys.excepthook = excepthook
 
    for command in commands:
        
        args = command.split(" ") if isinstance(command, str) else command
        if not isinstance(args, list):
            click.echo(f"args {args} is not list")
        click.echo(f"DEBUG: {args} {commands}")
        process = subprocess.run(
            args,
            executable=args[0],
            stdin=sys.stdin,
            stderr=sys.stderr,
            stdout=sys.stdout,
            env=env["env"],
            cwd=cwd,
        )

        if process.returncode != 0:
            raise Exception("Build command failed!")

def execute_buildsystem(buildsystem: str, arch, config: UnitializedProject, **kwargs):
    run_build_command(
        [[str(Path(__file__).parent.parent.joinpath("scripts", buildsystem)), *(kwargs.get("args") or [])]], arch, config, **kwargs
    )

        
available_buildsystems = ["meson", "cmake", "autotools", "cargo-apk"]