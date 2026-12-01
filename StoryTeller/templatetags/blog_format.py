import html
import re

from django import template
from django.utils.safestring import mark_safe

register = template.Library()


def _inline(text):
    """Escape input first, then add only the small set of supported Markdown tags."""
    text = html.escape(text, quote=True)
    text = re.sub(r"`([^`]+)`", r"<code>\1</code>", text)
    text = re.sub(r"\*\*([^*]+)\*\*", r"<strong>\1</strong>", text)
    text = re.sub(r"(?<!\*)\*([^*]+)\*(?!\*)", r"<em>\1</em>", text)
    return text


@register.filter
def blog_markdown(value):
    """Render a safe, intentionally small Markdown subset for blog post bodies."""
    lines = (value or "").replace("\r\n", "\n").replace("\r", "\n").split("\n")
    blocks = []
    paragraph = []
    list_items = []

    def flush_paragraph():
        if paragraph:
            blocks.append('<p class="mb-5 leading-8">' + "<br>\n".join(_inline(line) for line in paragraph) + "</p>")
            paragraph.clear()

    def flush_list():
        if list_items:
            blocks.append('<ul class="mb-5 list-disc space-y-2 pl-6">' + "".join('<li class="pl-1">' + _inline(item) + "</li>" for item in list_items) + "</ul>")
            list_items.clear()

    for line in lines:
        stripped = line.strip()
        if not stripped:
            flush_paragraph()
            flush_list()
        elif stripped.startswith("- ") or stripped.startswith("* "):
            flush_paragraph()
            list_items.append(stripped[2:])
        else:
            flush_list()
            heading = re.match(r"^(#{1,3})\s+(.+)$", stripped)
            quote = stripped.startswith("> ")
            if heading:
                flush_paragraph()
                level = len(heading.group(1)) + 1
                classes = "mb-3 mt-7 font-bold text-slate-900 " + ("text-2xl" if level == 2 else "text-xl" if level == 3 else "text-lg")
                blocks.append(f'<h{level} class="{classes}">' + _inline(heading.group(2)) + f"</h{level}>")
            elif quote:
                flush_paragraph()
                blocks.append('<blockquote class="my-5 border-l-4 border-indigo-300 pl-4 italic text-slate-600">' + _inline(stripped[2:]) + "</blockquote>")
            else:
                paragraph.append(line)

    flush_paragraph()
    flush_list()
    return mark_safe("\n".join(blocks))
