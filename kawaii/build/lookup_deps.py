import click 
from pathlib import Path
from typing import Dict, List

from .project import UnitializedProject

def lookup_deps_projects(projects: List[UnitializedProject]):
    for project in projects:
        lookup_deps_project(project, projects)

def lookup_deps_project(project: UnitializedProject, all_projects: List[UnitializedProject]):
    deps = dict()
 
    for dep in project.deps or []:
    
            dep = lookup_dep(dep, all_projects)
            if isinstance(dep, 
            UnitializedProject):
                deps[dep.name] = dep 
            else: 
                for dep in dep:
                    if deps.get(dep.name) is None:
                        deps[dep.name] = dep

                        depdep = lookup_deps_project(dep, all_projects)
                        dep.deps = list(depdep.values())
                        for dep in depdep.values():
                            deps[dep.name] = dep


    return deps

def lookup_dep(dep: str, all_projects: List[UnitializedProject], **kwargs) -> List[UnitializedProject]:
    if isinstance(dep, UnitializedProject):
        return [dep]
    if dep.endswith("/*"):
        category = dep.removesuffix("/*")
        projects = filter(lambda project : project.category == category, all_projects)

    else:
        allow_multiple = dep.startswith("**/")
        
        dep = dep.removeprefix("**/")
        projects = list(filter(lambda project : project.path.name.removesuffix(".kawaii") == dep,  all_projects))

        if not allow_multiple and len(projects) > 1:
            click.echo(f"{click.style(' ERROR ')} Multiple dependencies for {kwargs.get('project_name') or 'unknown'}: {list(projects)}")
            exit(1)
            
    return list(projects)
        
            