from graphlib import TopologicalSorter
from typing import Callable, List, Optional
from .project import FullyInitedProject, UnitializedProject

def sort_deps(projects: List[FullyInitedProject]):
  
    dicty = dict()
    for project in projects:
        name = project.name
     
        dicty[project.name] = list(map(lambda project : project.name if isinstance(project, UnitializedProject) else project, project.deps or []))
  
    sorter = TopologicalSorter(dicty)
    
    return sorter

