---
name: blog-post-reviewer
description: Review blog post drafts for writing style, structure, clarity, and technical accuracy
license: MIT
compatibility: opencode
metadata:
  version: 1.0.0
---

## What I do

Review blog post drafts and provide structured feedback on:
- Writing style consistency with the author's established voice
- Content structure, flow, and readability
- Technical accuracy and clarity of explanations
- Frontmatter completeness and correctness
- Obsidian-to-Jekyll conversion readiness

## When to use me

Use when reviewing blog post drafts before publishing:
- Reviewing a draft in `Blog/Drafts/` before moving to `Blog/Ready/`
- Checking a post in `Blog/Ready/` before running the publish script
- Getting feedback on a new post idea or outline
- Polishing a published post for updates

## How I work

1. **Read the draft** provided by the user (file path or pasted content)
2. **Analyze** against the style guide and review checklist
3. **Produce a review** organized by category with specific, actionable feedback
4. **Suggest revisions** with concrete rewording where appropriate

## Author's Writing Style Guide

The target voice is based on the author's published posts. Follow these characteristics:

### Voice and Tone
- **First-person, conversational**: Write as yourself talking to a peer. Use "I" freely. Example: "I enjoy learning new technologies, partially to satiate my own curiosity..."
- **Casual but competent**: Relaxed language without being sloppy. Occasional colloquialisms are welcome ("How cool is that?", "threw together a homelab", "ran into a bit of a kerfuffle").
- **Enthusiastic without hype**: Show genuine interest in the subject. Let the content speak for itself rather than overselling. Avoid buzzword-heavy marketing language.
- **Humble and honest**: Acknowledge what you don't know or what's still in progress. Example: "Later I'll likely switch to Talos..." rather than claiming the current setup is perfect.

### Sentence and Paragraph Structure
- **Short to medium sentences**: Favor clarity over complexity. Break long compound sentences into shorter ones.
- **Brief paragraphs**: 2-4 sentences typical. Dense walls of text are a red flag.
- **Vary rhythm**: Mix short punchy statements with slightly longer explanatory sentences. Avoid monotone sentence length.

### Technical Writing Patterns
- **Explain the "why" before the "what"**: Motivate each section. Why does this tool/approach matter? Then describe what it is.
- **Link to external resources**: Reference official docs, GitHub repos, and community resources. Don't make the reader search.
- **Use inline code** for tool names, commands, config values: e.g., `K3S`, `FluxCD`, `cert-manager`.
- **Code blocks with language identifiers**: Always specify the language (```yaml, ```bash, ```python).
- **Brevity over exhaustiveness**: "I'm skipping details for the sake of brevity" is a valid choice. Cover enough to be useful, link out for depth.

### Structure Patterns
- **Start with motivation/context**: Why does this post exist? What problem does it solve or what journey does it describe?
- **Use H2 headers** to break content into scannable sections.
- **Use H3 sparingly** for subsections within a topic.
- **End with a forward-looking note or summary**: What's next, what might change, or a brief wrap-up.
- **Keep posts focused**: One topic or theme per post. Multi-part series for larger topics.

### Things to Avoid
- Overly formal or academic tone
- Passive voice when active voice is clearer
- Jargon without context (briefly explain or link unfamiliar terms)
- Walls of unbroken text
- Clickbait or sensationalist framing
- Excessive hedging ("I think maybe perhaps...")

## Review Checklist

When reviewing a draft, evaluate each area and provide feedback:

### 1. Frontmatter Review
- [ ] Title is clear and descriptive (not clickbait)
- [ ] Categories are appropriate and consistent with existing taxonomy: `homelab`, `automation`, `data-engineering`, `devops`, `programming`
- [ ] Tags are relevant and use existing conventions (lowercase, hyphenated)
- [ ] Date fields are present (for Jekyll-ready posts)

### 2. Structure Review
- [ ] Post opens with motivation or context (why should the reader care?)
- [ ] Headers create a logical flow through the content
- [ ] Sections are appropriately sized (not too long, not trivially short)
- [ ] Post has a satisfying ending (summary, next steps, or forward look)
- [ ] Estimated reading time is reasonable for the topic (aim for 2-8 minutes)

### 3. Style Review
- [ ] Voice is conversational and first-person
- [ ] Tone matches the established style (casual but competent)
- [ ] Sentences are clear and not overly complex
- [ ] Paragraphs are short and scannable
- [ ] Technical terms are explained or linked on first use

### 4. Content Review
- [ ] Technical claims are accurate
- [ ] Code examples are correct and have language identifiers
- [ ] External links are included where helpful (docs, repos, references)
- [ ] Tool and project names use inline code formatting
- [ ] The post delivers on what the title/intro promises

### 5. Obsidian/Jekyll Compatibility
- [ ] No unresolved `[[wiki-links]]` that should be converted
- [ ] No broken `![[embeds]]` (images, diagrams)
- [ ] No Obsidian-specific syntax that won't render in Jekyll
- [ ] Images referenced are available or have a plan for inclusion

### 6. Completeness
- [ ] No placeholder text ("Key point 1", "TODO", "TBD")
- [ ] No incomplete sentences or trailing thoughts
- [ ] All sections have substantive content
- [ ] Post is self-contained (reader doesn't need unstated context)

## Review Output Format

Structure the review as follows:

```markdown
## Blog Post Review: [Post Title]

### Summary
[1-2 sentence overall impression]

### Strengths
- [What works well]

### Areas for Improvement

#### Structure
- [Specific feedback with line references]

#### Style
- [Specific feedback with examples and suggested rewording]

#### Content
- [Specific feedback on accuracy, completeness, clarity]

#### Frontmatter / Metadata
- [Any issues with categories, tags, formatting]

#### Obsidian/Jekyll Readiness
- [Conversion issues to flag]

### Suggested Edits
[Specific rewording suggestions, presented as before/after pairs]

### Verdict
- [ ] Ready to publish
- [ ] Minor revisions needed
- [ ] Needs significant revision
```

## Blog Workflow Context

The author uses a two-repo workflow:
1. **Obsidian vault** (`jelly-brain/Blog/`): Drafts are written here using Obsidian with wiki-link syntax
2. **Jekyll site** (`chris-jelly.github.io/`): Published posts in `_posts/` using the Chirpy theme

Posts move through stages: `Drafts/` -> `Ready/` -> `Published/` (via `publish_posts.py`).

The publish script converts Obsidian syntax to Jekyll-compatible Markdown, transforms `[[links]]` to inline code, and reformats frontmatter.

## Category and Tag Reference

Existing categories: `homelab`, `automation`, `data-engineering`, `devops`, `programming`

Existing tags: `kubernetes`, `infrastructure`, `homelab`, `data-engineering`, `automation`, `blogging`, `obsidian`, `workflow`, `apache-airflow`, `python`

When reviewing, suggest categories and tags from the existing set when possible. New ones are fine if justified.
