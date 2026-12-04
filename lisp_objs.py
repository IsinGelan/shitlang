
from typing import Iterable, Self

INDENT = "    "

def first_line(indent_level: int, *words: str, start_indent: bool = False) -> str:
    """first_line might be attached to the end previous section, instead of indented"""
    return INDENT * (indent_level * start_indent) + " ".join(words)
def line(indent_level: int, *words: str) -> str:
    """Indented line"""
    return INDENT * indent_level + " ".join(words)

def indented_block(
        first_line_strs: list[str],
        children: list["LispObject"],
        indent: int = 0,
        start_indent: bool = False) -> str:
    """Indented Block with *first line*.\n
    First line has indentation level `indent`,
    the content of the block (`children`) are indented one deeper.
    Every child starts on a new line."""
    return (
        first_line(indent, *first_line_strs, start_indent=start_indent)
        + "\n"
        + "".join(
            child.to_hddl_str(indent+1, start_indent=True) + "\n"
            for child in children)
        + line(indent,")")
    )


# ================================
class LispObject:
    """Any LISP-style object. Subclasses for each kind of layout."""
    def to_hddl_str(self, indent: int = 0, start_indent: bool = False) -> str:
        """first_line might be attached to the end previous section, instead of indented.\n
        start_indent: if False, no indent will come before the first line of the result"""
        # cannot create generic LispObject
        raise NotImplementedError()

class Comment(LispObject):
    """Commment. starting with a `;`"""
    # comment: str

    def __init__(self, comment: str):
        self.comment = comment

    def to_hddl_str(self, indent = 0, start_indent = False):
        return first_line(indent, ";", self.comment, start_indent=start_indent)#+"\n"

class Name(LispObject):
    """Literal string for names etc"""
    # name: str

    def __init__(self, name: str):
        self.name = name

    def to_hddl_str(self, indent = 0, start_indent = False):
        return first_line(indent, self.name, start_indent=start_indent)

class Val(LispObject):
    """Values like integers"""
    # value: str | int

    def __init__(self, value: str | int):
        self.value = value
        if isinstance(value, str):
            raise ValueError(f"Are strings ever used?: {value}")
    
    def to_hddl_str(self, indent = 0, start_indent = False):
        return first_line(indent, repr(self.value), start_indent=start_indent)

class KeyVal(LispObject):
    """E.g. for `:precondition ()`. Does not have surrounding parentheses"""
    # key: str
    # val: LispObject

    def __init__(self, key: str, val: LispObject):
        self.key = key
        self.val = val

    def to_hddl_str(self, indent = 0, start_indent = False):
        valstr = self.val.to_hddl_str(indent)
        return first_line(indent, self.key, valstr, start_indent=start_indent)

# ----------------------
class Multi(LispObject):
    """Any LISP object with multiple children"""
    # children: list[LispObject]


class HeadArgs(Multi):
    """Any LISP object with multiple children and a header"""
    # head: str
    # children: list[LispObject]

    def __init__(self, head: str, children: list[LispObject]):
        self.head = head
        self.children = list(children)

class HeadArgsInline(HeadArgs):
    """
    Header and children inline, e.g:\n
        ( = ?dim nether )

    where `head="="`
    """

    def to_hddl_str(self, indent = 0, start_indent = False):
        children_strs = [child.to_hddl_str(indent+1) for child in self.children]
        return first_line(indent, "(", self.head, *children_strs, ")", start_indent=start_indent)

class HeadArgsFirstChildInline(HeadArgs):
    """
    Header and first child inline, rest indented, e.g:\n
        ( :task acquire-item
            ...
            ... 

    where `head=":task", children[0]="acquire-item"`
    """

    def to_hddl_str(self, indent = 0, start_indent = False):
        assert len(self.children)
        first_child, *remaining_children = self.children
        first_child_str = first_child.to_hddl_str()
        first_line_strs = ["(", self.head, first_child_str]
        return indented_block(
            first_line_strs,
            remaining_children,
            indent=indent,
            start_indent=start_indent)

class HeadArgsIndented(HeadArgs):
    """
    Header inline, children indented, e.g:\n
        ( :types
            Block - object
            ... 

    where `head=":types"`
    """

    def to_hddl_str(self, indent = 0, start_indent = False):
        first_line_strs = ["(", self.head]
        return indented_block(
            first_line_strs,
            self.children,
            indent=indent,
            start_indent=start_indent)

class List(Multi):
    """Any LISP object resembling a list (having no header)"""

    def __init__(self, children: Iterable[LispObject]):
        self.children = list(children)

    def __add__(self, other: Self | list[LispObject]) -> Self:
        if isinstance(other, List):
            return self.__class__(self.children + other.children)
        if isinstance(other, list):
            return self.__class__(self.children + other)
        raise TypeError(f"Cannot concatenate {type(other)} to List")

    def __radd__(self, other: list[LispObject]) -> Self:
        if isinstance(other, List):
            return self.__class__(other.children + self.children)
        if isinstance(other, list):
            return self.__class__(other + self.children) 
        raise TypeError(f"Cannot concatenate {type(other)} to List")

class ListInline(List):
    """
    All list elements (children) in one line, e.g:\n
        ( killed_becomes ?entity ?res_item )
    """

    def to_hddl_str(self, indent = 0, start_indent = False):
        children_strs = [child.to_hddl_str(indent+1) for child in self.children]
        return first_line(indent, "(", *children_strs, ")", start_indent=start_indent)

class ListIndented(List):
    """
    All list elements (children) indented, e.g:\n
        (
            ...,
            ... 
        )
    """

    def to_hddl_str(self, indent = 0, start_indent = False):
        first_line_strs = ["("]
        return indented_block(
            first_line_strs,
            self.children,
            indent=indent,
            start_indent=start_indent)
