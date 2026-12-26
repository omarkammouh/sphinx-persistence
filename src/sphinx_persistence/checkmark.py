"""The ``checkmark`` role: a checkbox that the author types in the text.

``{checkmark}`Label``` or ``{checkmark}`Label <name>``` writes a normal HTML
checkbox with a stable id, so data-manager.js saves it like any other field and
Export, Import and Reset include it.
"""

import html
import re
import zlib

from docutils import nodes
from sphinx.transforms import SphinxTransform
from sphinx.transforms.post_transforms import SphinxPostTransform
from sphinx.util import logging
from sphinx.util.docutils import SphinxRole

logger = logging.getLogger(__name__)

# Part of the key under which the reader's tick is saved. It is also the prefix
# of the checkboxes that `persistence_part_heading_pages` used to add, so a book
# that changes over can keep the ticks of its readers. Do not change it.
ID_PREFIX = "progress-part-"


class checkmark(nodes.Inline, nodes.Element):
    """A checkbox with a label, both kept as attributes."""


def slugify(text):
    """Same rules as slugify() in progress-checkboxes.js."""
    slug = re.sub(r"[^a-z0-9]+", "-", text.lower()).strip("-")[:60]
    # A label without any Latin letter or digit still needs its own stable id.
    return slug or f"{zlib.crc32(text.encode('utf-8')):08x}"


def take_out(node):
    """Remove a checkbox and the space in front of it, unless a word follows directly."""
    parent = node.parent
    index = parent.index(node)
    before = parent[index - 1] if index else None
    after = parent[index + 1].astext() if index + 1 < len(parent) else ""
    parent.remove(node)
    if isinstance(before, nodes.Text) and not re.match(r"\w", after):
        parent.replace(before, nodes.Text(before.astext().rstrip()))


class CheckmarkRole(SphinxRole):
    def run(self):
        text = nodes.unescape(self.text)
        match = re.match(r"(.+?)\s*<([^<>]+)>$", text, re.DOTALL)
        label, name = match.groups() if match else (text, text)
        node = checkmark(self.rawtext, label=label, name=name)
        self.set_source_info(node)
        return [node], []


class CheckmarkIds(SphinxTransform):
    """Give every checkbox on a page its own id."""

    # Before Sphinx collects titles and the table of contents (880).
    default_priority = 870

    def apply(self, **kwargs):
        used = set()
        for node in list(self.document.findall(checkmark)):
            parent = node.parent
            if isinstance(parent, nodes.title) and isinstance(parent.parent, nodes.section):
                # The table of contents copies headings, and with them the checkbox.
                logger.warning(
                    "a checkmark cannot be part of a heading; put it below the heading",
                    location=node, type="sphinx_persistence", subtype="checkmark",
                )
                take_out(node)
                continue
            slug = unique = slugify(node["name"])
            count = 1
            while unique in used:
                count += 1
                unique = f"{slug}-{count}"
            if unique != slug:
                logger.warning(
                    "two checkmarks on this page have the name %r; the id of this one is %r. "
                    "Give it a name of its own: {checkmark}`%s <another-name>`",
                    slug, unique, node["label"],
                    location=node, type="sphinx_persistence", subtype="checkmark",
                )
            used.add(unique)
            node["checkbox_id"] = ID_PREFIX + unique
            node["alone"] = isinstance(parent, nodes.paragraph) and all(
                child is node or not child.astext().strip() and not isinstance(child, checkmark)
                for child in parent.children
            )


class RemoveCheckmarks(SphinxPostTransform):
    """Leave the checkboxes out of PDF, EPUB, text and other output on paper."""

    default_priority = 10

    def run(self, **kwargs):
        builder = self.app.builder
        if builder.format == "html" and builder.name != "epub":
            return
        for node in list(self.document.findall(checkmark)):
            parent = node.parent
            take_out(node)
            # Do not leave an empty paragraph or list item behind.
            while not parent.astext().strip() and isinstance(
                parent,
                (nodes.paragraph, nodes.list_item, nodes.bullet_list, nodes.enumerated_list,
                 nodes.block_quote),
            ) and not list(parent.findall(nodes.image)):
                empty, parent = parent, parent.parent
                parent.remove(empty)


def visit_checkmark_html(self, node):
    kind = "part" if node["alone"] else "inline"
    self.body.append(
        f'<label class="progress-check progress-check--{kind}">'
        f'<input type="checkbox" class="progress-check__box" id="{node["checkbox_id"]}">'
        f'<span class="progress-check__label">{html.escape(node["label"])}</span></label>'
    )
    raise nodes.SkipNode


def skip_checkmark(self, node):
    raise nodes.SkipNode


def setup(app):
    app.add_node(
        checkmark,
        html=(visit_checkmark_html, None),
        **{name: (skip_checkmark, None) for name in ("latex", "text", "man", "texinfo")},
    )
    app.add_role("checkmark", CheckmarkRole())
    app.add_transform(CheckmarkIds)
    app.add_post_transform(RemoveCheckmarks)
