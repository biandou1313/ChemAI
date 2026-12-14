import katex from 'katex'
import 'katex/contrib/mhchem'
import { marked } from 'marked'
import { useMemo } from 'react'

function renderChem(raw: string): string {
  if (!raw) return ''
  try {
    const blocks: { key: string; tex: string; display: boolean }[] = []
    let idx = 0
    let html = raw
    html = html.replace(/\$\$([\s\S]*?)\$\$/g, (_m, tex: string) => {
      const key = `\uE000LATEX${idx}\uE001`
      blocks.push({ key, tex, display: true })
      idx += 1
      return key
    })
    html = html.replace(/\$(?!\$)([\s\S]*?)\$/g, (_m, tex: string) => {
      const key = `\uE000LATEX${idx}\uE001`
      blocks.push({ key, tex, display: false })
      idx += 1
      return key
    })
    html = marked.parse(html, { breaks: true, gfm: true }) as string
    for (const b of blocks) {
      try {
        const rendered = katex.renderToString(b.tex, {
          displayMode: b.display,
          throwOnError: false,
          trust: true,
        })
        html = html.replace(b.key, rendered)
      } catch {
        html = html.replace(b.key, b.tex)
      }
    }
    return html
  } catch {
    return `<p>${raw}</p>`
  }
}

export function ChemMarkdown({ content }: { content: string }) {
  const html = useMemo(() => renderChem(content), [content])
  return (
    <div
      className="qcard-body text-[14px] leading-relaxed"
      dangerouslySetInnerHTML={{ __html: html }}
    />
  )
}
