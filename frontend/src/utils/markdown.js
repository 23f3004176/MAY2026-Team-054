/**
 * Minimal Markdown renderer for AI-generated text (chat replies, report
 * summaries). Gemini returns prose with fences, bold, and bullet lists, and
 * printing that raw shows literal ``` and collapses every newline.
 *
 * Everything is HTML-escaped *before* any formatting runs, so the output is
 * safe to hand to v-html: no tag from the model can survive as markup. Only
 * the subset the assistant actually emits is supported — no need for a
 * markdown dependency in the bundle.
 */

const HTML_ESCAPES = {
  '&': '&amp;',
  '<': '&lt;',
  '>': '&gt;',
  '"': '&quot;',
  "'": '&#39;',
}

const CODE_PLACEHOLDER = /^\[\[habitia-code-(\d+)\]\]$/

export function escapeHtml(value) {
  return String(value ?? '').replace(/[&<>"']/g, (char) => HTML_ESCAPES[char])
}

function renderInline(text) {
  return text
    .replace(/`([^`]+)`/g, '<code>$1</code>')
    .replace(/\*\*([^*]+)\*\*/g, '<strong>$1</strong>')
    .replace(/(^|[\s(])\*([^*\n]+)\*/g, '$1<em>$2</em>')
    .replace(/(^|[\s(])_([^_\n]+)_/g, '$1<em>$2</em>')
    // Only http(s)/mailto targets become links; anything else stays as text.
    .replace(
      /\[([^\]]+)\]\((https?:\/\/|mailto:)([^)\s]+)\)/g,
      '<a href="$2$3" target="_blank" rel="noopener noreferrer">$1</a>',
    )
    .replace(/\n/g, '<br>')
}

const LIST_ITEM = /^\s*(?:[-*•]\s+|\d+[.)]\s+)/

function renderList(lines) {
  const ordered = /^\s*\d+[.)]\s+/.test(lines[0])
  const items = lines
    .map((line) => line.replace(LIST_ITEM, ''))
    .map((item) => `<li>${renderInline(item)}</li>`)
    .join('')
  return ordered ? `<ol>${items}</ol>` : `<ul>${items}</ul>`
}

function renderProse(lines) {
  if (!lines.length) return ''
  const heading = lines.length === 1 && lines[0].match(/^(#{1,6})\s+(.*)$/)
  if (heading) {
    const level = Math.min(heading[1].length + 2, 6)
    return `<h${level}>${renderInline(heading[2])}</h${level}>`
  }
  return `<p>${renderInline(lines.join('\n'))}</p>`
}

function renderBlock(block) {
  const lines = block.split('\n').filter((line) => line.trim())
  if (!lines.length) return ''

  // Models routinely start a list on the line right after its lead-in, with
  // no blank line between, so runs are detected per line rather than per
  // block: "You have 2 bills:" + two "- ..." lines is a paragraph then a list.
  const html = []
  let run = []
  let runIsList = LIST_ITEM.test(lines[0])

  const flush = () => {
    if (run.length) html.push(runIsList ? renderList(run) : renderProse(run))
    run = []
  }

  for (const line of lines) {
    const isList = LIST_ITEM.test(line)
    if (isList !== runIsList) {
      flush()
      runIsList = isList
    }
    run.push(line)
  }
  flush()

  return html.join('')
}

export function renderMarkdown(source) {
  const escaped = escapeHtml(source).replace(/\r\n?/g, '\n')

  // Pull fenced code out first so its contents are never treated as markup.
  const codeBlocks = []
  const withoutCode = escaped.replace(
    /```([\w+-]*)\n?([\s\S]*?)```/g,
    (_match, language, code) => {
      const languageClass = language ? ` class="language-${language}"` : ''
      codeBlocks.push(`<pre><code${languageClass}>${code.replace(/\n$/, '')}</code></pre>`)
      return `\n\n[[habitia-code-${codeBlocks.length - 1}]]\n\n`
    },
  )

  return withoutCode
    .split(/\n{2,}/)
    .map((block) => {
      const placeholder = block.trim().match(CODE_PLACEHOLDER)
      return placeholder ? codeBlocks[Number(placeholder[1])] : renderBlock(block)
    })
    .filter(Boolean)
    .join('')
}
