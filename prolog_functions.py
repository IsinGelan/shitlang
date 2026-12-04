

from typing import Iterator

from .shit_objs import (
    Action,
    ComparisonExpr,
    DomainFile,
    FactExpr,
    IdentifierConst,
    IdentifierParam,
    Param,
    ShitObjects,
    Task,
    TaskCall,
    ValuedExpr,
    Method)
from .helpers import dir_here

HEADER_PATH = dir_here() + "/dom_red_header.pro"

STD_PROLOG_EXPORT = "domain.pro"
STD_FACTS_FILE = "domain_facts.pro"

SUCCESS_INDICATOR = "SUCCESS"
FAILURE_INDICATOR = "FAILURE"

FAILURE_ELEMENTS = (set(), {"FAILURE"}, set())

# ================================
def fact_in_effect(fact: FactExpr) -> bool:
    """whether fact appears in the effect of any action"""
    parent, field = fact._origin
    if parent is None or field is None:
        return False
    if isinstance(parent, Action):
        return fact in parent.postcondition
    return False 

def domain_static_preds(domain: DomainFile) -> set[str]:
    """Returns a names for all predicates that are static in the domain,
    i.e., do not appear in the effect of any method or action."""
    facts = domain.traverse(lambda node, path: isinstance(node, FactExpr))
    effect_facts: list[FactExpr] = (fact for fact, _ in facts if fact_in_effect(fact))
    all_preds = {pred.name for pred in domain.declared_predicates}    
    return all_preds - {fact.predicate_name for fact in effect_facts}

# ================================
def executable_code_name(ex: Action | Method | Task) -> str:
    """Name of the executable in the prolog code"""
    if isinstance(ex, Action):
        return ex.action_name.replace("-", "_")
    if isinstance(ex, Task):
        return ex.task_name.replace("-", "_")
    if isinstance(ex, Method):
        return ex.task_name.replace('-', '_')

def executable_repr_name(ex: Action | Method | Task) -> str:
    """Name representing the executable, differentiates between methods and tasks"""
    if isinstance(ex, Action):
        return ex.action_name.replace("-", "_")
    if isinstance(ex, Task):
        return ex.task_name.replace("-", "_")
    if isinstance(ex, Method):
        return ex.full_name.replace("-", "_")

def type_pred_name(type_name: str) -> str:
    """Name of the prolog predicate of the type `type_name`"""
    return "type" + type_name

def prolog_variable(p: Param | ValuedExpr) -> str:
    """Prolog variable expression for a shitlang variable or parameter"""
    if isinstance(p, Param):
        return p.name.capitalize()
    if isinstance(p, IdentifierConst):
        return p.name
    if isinstance(p, IdentifierParam):
        return p.name.capitalize()
    raise ValueError("Expected Param or Identifier Argument. Other argument "
                     "types are not implemented for domain reduction")
def prolog_args(args: list[Param | ValuedExpr]) -> str:
    """Prolog predicate arguments from shitlang parameters or arguments"""
    if not args:
        return ""
    return "(" + ", ".join(prolog_variable(arg) for arg in args) + ")"

def prolog_fact(fact: FactExpr) -> str:
    """gives capital names to the variables"""
    return fact.predicate_name + prolog_args(fact.args)

def prolog_comp_expr(comp: ComparisonExpr) -> str:
    """Prolog comparison expression"""
    left = prolog_variable(comp.left)
    right = prolog_variable(comp.right)
    assert comp.operator == "="
    return f"{left} = {right}"

def prolog_executable_call(call: TaskCall) -> str:
    """Prolog call for a action / method"""
    return call.task_name.replace("-", "_") + prolog_args(call.args)

def prolog_type_def(cons: ShitObjects) -> Iterator[str]:
    """Prolog type definition for a constant"""
    for name in cons.names:
        yield f"type{cons.type}({name})."

def necessary_consts_for_executable(ex: Action | Method) -> set[str]:
    """Returns the names of all constants in the executable."""
    res = ex.traverse(lambda node, path: isinstance(node, IdentifierConst))
    return {const.name for const, _ in res}

def domain_reduction_header() -> str:
    """Header containing methods for domain reduction"""
    with open(HEADER_PATH, encoding="utf-8") as f:
        return f.read()
