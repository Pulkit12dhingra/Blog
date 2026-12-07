# Blog Editorial and Writing Guidelines

This guide defines the editorial standard for Byte-Sized Brilliance. It is based on recurring patterns across the existing blog: practical tutorials, concept explainers, code-first guides, long technical series, and project walkthroughs. It preserves the site's established visual language while making the writing and review expectations consistent for future contributions.

## 1. Editorial identity

### Audience
Write primarily for developers and technically curious readers who want to understand how something works and how to apply it. Assume basic programming literacy when the topic warrants it, but explain specialist concepts before relying on them.

### Voice and tone
- Clear, technically grounded, approachable, and confident without sounding promotional.
- Teach like an experienced engineer explaining a design to another engineer.
- Prefer precise, direct sentences over hype, grand claims, or filler.
- Use first-person plural ("we") naturally when guiding the reader through a build; use direct address ("you") when giving a concrete instruction.
- Explain jargon on first use. Use analogies selectively to clarify a difficult idea, then return to the actual mechanism.
- Avoid repeated rhetorical openings, excessive exclamation marks, emojis, fake suspense, and generic phrases such as "revolutionizing the industry".
- Do not overstate what a demo proves. Separate conceptual illustration, synthetic experiment, local prototype, and production-ready implementation.

### The reader promise
A reader should understand:
1. what problem or concept the article addresses;
2. why it matters;
3. how the proposed approach works;
4. how to reproduce or adapt it;
5. what trade-offs, limitations, and next steps remain.

## 2. Choosing the article shape

Do not force every post into an identical template. Choose the structure that serves the material.

### Concept explainer
Use when the goal is to teach a concept (for example, event loops, graph traversal, model evaluation).
- Start with the problem and the mental model.
- Define the key terms.
- Explain the mechanism in a logical progression.
- Use a small example before a larger one.
- Compare alternatives and explain when to use each.
- Close with practical takeaways and references.

### Hands-on tutorial
Use when the reader should build or run something.
- State what will be built and what the result will do.
- List prerequisites, environment, versions, and credentials where relevant.
- Show setup and project structure.
- Build in small, verifiable steps.
- Explain each important code section and its output.
- Include common failure modes or troubleshooting where useful.
- Finish with how to run, validate, extend, and clean up the example.

### Project or architecture walkthrough
Use when explaining a repository or multi-component system.
- Begin with the user problem and system goal.
- Show the architecture and data flow before diving into implementation.
- Explain why components and boundaries exist, not just what files they occupy.
- Walk through the lifecycle end to end.
- Link to the exact source files and runnable examples.
- Discuss trade-offs, failure handling, observability, security, and what is deliberately out of scope.

### Multi-part series
- Give the series a clear purpose and explain what the current part covers.
- Briefly connect to the previous part and preview the next only when it helps.
- Use consistent part naming, section conventions, and navigation across all installments.
- Each part must still make sense when opened directly; include the context needed to follow it.
- Avoid repeating entire explanations from earlier parts. Link back and recap only what is necessary.
- Keep series navigation accurate: previous, current, and next links must resolve to the correct article.

## 3. Recommended article flow

Use this as a flexible outline, not a rigid checklist:

1. **Title and metadata** — specific, descriptive, and aligned with the article's actual scope.
2. **Opening** — 1–3 useful paragraphs establishing the problem, context, and why the reader should care.
3. **What the reader will learn** — a short list for longer tutorials or broad guides; omit it when it adds no value.
4. **Prerequisites and setup** — required knowledge, software, versions, credentials, and assumptions.
5. **Core explanation or build** — logically ordered sections, each with one clear purpose.
6. **Worked examples** — code, output, diagrams, tables, or traces, with explanation around them.
7. **Practical considerations** — trade-offs, edge cases, security, performance, cost, or operational concerns where relevant.
8. **Conclusion** — summarize the main lesson and what the reader can do next.
9. **References and navigation** — authoritative sources, repository links, related articles, and series navigation.

Short posts may omit sections. Long posts should normally use a table of contents when the page structure warrants it.

## 4. Prose and explanation standards

### The prose/code relationship
The blog is a technical publication, not a code pastebin. Prose must carry the teaching.

For every substantial code block:
- **Before:** explain the question the code answers, its role in the larger example, and any important assumptions.
- **Code:** show only the relevant implementation. Avoid dumping an entire repository file if a focused excerpt teaches the point better.
- **After:** explain the important lines, expected result, and why the behaviour matters. Mention what to observe when the code runs.

Do not place several large code blocks back-to-back without explanatory prose. A code-heavy reference page can be appropriate, but it still needs context, navigation, and explanation.

There is no fixed prose-to-code percentage. Use enough prose that a reader can follow the reasoning without reverse-engineering the code. A good practical test: if the code blocks were temporarily removed, would the article still explain the concepts and design decisions? If not, add the missing explanation.

### Paragraphs
- Keep paragraphs focused on one idea, usually 2–5 sentences.
- Explain cause and effect, not just a sequence of actions.
- Use transitions so sections feel like one lesson rather than disconnected notes.
- Avoid repeating the heading in the first sentence.
- Expand important decisions: why this approach, what alternatives exist, and when the choice changes.

### Lists and callouts
- Use bullets for genuinely parallel items, prerequisites, steps, or concise comparisons.
- Use numbered lists when order matters.
- Use tables for compact comparisons, not as a substitute for explanation.
- Use Bootstrap alert/callout styles sparingly for a real warning, key insight, or useful analogy. Do not put ordinary introductory prose in a callout.
- Use blockquotes for quotations, not as decorative emphasis.

## 5. Code example standards

### Correctness and reproducibility
- Prefer examples that can be copied and run with minimal editing.
- State the working directory and filename when they matter.
- Include imports and necessary surrounding context, or clearly label a snippet as partial.
- Identify required environment variables and show placeholders, never real credentials or secrets.
- Pin or state relevant library/runtime versions when APIs are version-sensitive.
- Do not mix incompatible versions or APIs in one example.
- Avoid deprecated APIs unless the article is explicitly about migration; label them clearly.
- Handle errors and cleanup where they are central to the concept.
- Use realistic names and data. Mark mock data and simplified implementations explicitly.
- Never fabricate output, benchmark numbers, test results, or claims that code was executed.
- If output is deterministic and useful, show it. If it varies, explain what should be observed instead of promising exact output.
- Prefer secure defaults. Do not teach unsafe patterns without a clear warning and a safer alternative.

### Formatting
Use the established Prism structure and specify the correct language:

```html
<pre><code class="language-python">def example() -> str:
    return "Hello, world!"
</code></pre>
```

Use appropriate language identifiers such as `language-python`, `language-bash`, `language-json`, `language-javascript`, `language-typescript`, `language-sql`, or `language-yaml`.

- Use inline `<code>` for commands, filenames, identifiers, parameters, and short expressions.
- Use fenced-style HTML `<pre><code>` blocks for multi-line code and terminal sessions.
- Keep indentation intact. Do not let HTML entities or formatting corrupt code.
- Label shell commands as shell/bash, not Python.
- Separate command input from output when that improves clarity.
- Use comments to explain non-obvious choices, not to narrate every line.
- Keep examples consistent with the linked repository. If the article intentionally simplifies the implementation, say what was omitted.

### Project links
When code lives in another repository:
- Link to the exact file or notebook, not only the repository root.
- Link to the README for setup and the repository for the complete project.
- Check branch names and paths before publishing.
- Explain whether the article's snippet is illustrative or matches the current implementation.
- If a code sample has changed since publication, update the article or clearly identify the version/commit it represents.

### Fixed length and technical-code baseline

- Standalone technical articles should target **2,000–2,300 words of prose**. The hard maximum is **2,500 prose words** per article.
- Count article prose separately from code blocks, captions, references, series navigation, metadata and page chrome. Report the prose count and estimated reading time during editorial review.
- A typical article at this length will take roughly 10–15 minutes to read. Do not shorten a technically complete explanation merely to force a five-minute read.
- Every technical article must include at least one meaningful, practical, language-labelled code example that demonstrates its central subject. Include enough setup and context for a reader to understand how to adapt it.
- Prefer a runnable end-to-end example. If a provider SDK or external service is required, state the tested/expected version, dependencies, configuration and which parts are illustrative. Do not present adapter pseudocode as a provider's real API.
- Explain code before and after each substantial block. State expected behaviour, important design choices, limitations and failure handling.
- Validate code by execution where feasible. Record the exact command and environment. If execution is not feasible, state that it received static review only; never imply it was tested.
- Use synthetic data and nonfunctional placeholders. Never include secrets, private user data, payment information or confidential material.
- Non-technical editorial or announcement posts are exempt from the code requirement. Do not add irrelevant code to satisfy a checklist.
- If a topic needs more than 2,500 prose words, split it into a coherent series. Each technical installment must independently meet the code-example requirement and remain within the per-article hard cap.
- Do not pad an article to reach the target. If the subject cannot support the target without repetition, propose a shorter format and record why it is an exception rather than adding filler.

## 6. Technical accuracy and trust

- Verify claims against primary documentation, source code, standards, or reproducible experiments.
- Prefer official documentation and original papers for API behaviour, specifications, and research claims.
- Cite or link sources close to the claim they support. Include a references section for substantial research or survey-style articles.
- Distinguish facts, interpretation, assumptions, and recommendations.
- Explain meaningful limitations: model uncertainty, evaluation gaps, synthetic data, toy scale, missing production controls, or incomplete security boundaries.
- Avoid saying "secure", "production-ready", "real-time", "state-of-the-art", or "guaranteed" without a precise basis.
- For benchmarks, state hardware, versions, dataset, measurement method, repetitions, and caveats when applicable.
- For AI/agent content, be explicit about model/provider dependencies, nondeterminism, tool permissions, prompt-injection exposure, evaluation boundaries, and human oversight where relevant.
- For security-sensitive topics, describe the threat model and do not imply that a single control (for example, a subprocess boundary) is a complete sandbox.

## 7. HTML and site conventions

### Page shell
New articles should follow the current standalone article shell and shared site assets. Inspect a recent post before copying the shell; do not blindly copy stale metadata or obsolete dependencies.

Common conventions include:
- `<html lang="en">`, UTF-8 charset, responsive viewport, author metadata, and a meaningful description.
- A unique canonical URL under `https://pulkit12dhingra.github.io/Blog/content/`.
- A descriptive `<title>` and matching Open Graph and Twitter title/description/image metadata.
- The existing favicon and shared stylesheets: `../data/style.css` and `../data/blog-post.css`.
- Existing Bootstrap and Prism integration consistent with the current page shell.
- A main content wrapper using the established `container mt-4` layout.
- A page heading and a return-to-home link, followed by the established divider and article content.

Do not introduce a second design system or add one-off CSS when existing shared styles can achieve the result. If a shared component genuinely needs to change, keep that change separate and explain its effect on existing posts.

### Heading hierarchy
- The page title is the visible article heading (currently commonly an `h2` in the page shell).
- Use `h4` for major article sections and `h5` for subsections, matching `data/blog-post.css`.
- Do not skip heading levels for visual sizing.
- Headings should describe the content, not be vague labels such as "More" or "Stuff".
- Number sections only when the article is a sequential walkthrough or the numbering helps navigation. Keep numbering consistent after edits.

### HTML quality
- Use semantic elements: paragraphs, headings, ordered/unordered lists, tables, figures, and code blocks appropriately.
- Nest elements correctly. Do not put block elements inside paragraphs.
- Escape special characters where required and use valid attributes.
- Add descriptive `alt` text to meaningful images; decorative images should not carry redundant descriptions.
- External links that open a new tab should include `target="_blank"` and `rel="noopener noreferrer"`.
- Use responsive Bootstrap classes already present in the site.
- Avoid inline styles unless there is a clear reason and no shared class is suitable.

### Tables, images, diagrams
- Give tables clear headers and keep them readable on mobile; wrap wide tables responsively when needed.
- Add a short explanation before a diagram or image and a caption/alt description where useful.
- Diagrams should clarify architecture, sequence, data flow, or comparison—not decorate the page.
- Keep image paths correct relative to the article and store blog assets in `img/`.

## 8. Series navigation and cross-linking

- Use the established Bootstrap alert/navigation pattern already present in related series articles; inspect the most recent matching series before adding it.
- Put navigation in a consistent position and use consistent wording across all parts.
- Verify previous/next links and the series landing or introductory article.
- Cross-link related posts where they genuinely help the reader. Use descriptive link text rather than "click here".
- Avoid circular or irrelevant linking merely to increase link count.

## 9. Homepage metadata and publishing

When adding a new article:
1. Create the standalone HTML file under `content/`.
2. Add images or diagrams under `img/` if required.
3. Add exactly one matching object to `data/blogData.json` using the existing schema (`file`, `title`, `summary`, `date`).
4. Ensure the `file` value matches the article filename exactly.
5. Keep the homepage title and summary accurate and concise; do not duplicate the entire introduction.
6. Validate that the JSON parses and that the homepage entry points to the correct article.
7. Check canonical and social URLs against the final deployed path.

For an existing article, update homepage metadata only when the title, summary, or publication metadata genuinely changes. Preserve unrelated entries and formatting.

## 10. Suggested writing workflow

1. **Inspect:** read this guide, the shared CSS, and at least two relevant existing articles. Prefer one recent, well-structured article and one article in the same topic/series.
2. **Plan:** define the reader, learning outcome, assumptions, and section sequence before drafting.
3. **Verify:** inspect the actual code/repository and primary references before writing implementation claims.
4. **Draft:** write the narrative first, then add code where it proves or demonstrates the explanation.
5. **Reconcile:** compare every snippet, command, output, version, and link with the source of truth.
6. **Edit:** remove repetition, filler, unsupported claims, overly long paragraphs, and unnecessary code dumps.
7. **Validate:** run structural checks and execute examples where feasible. Record anything not tested.
8. **Review:** use the checklist below before requesting review.

## 11. Pull request editorial checklist

### Content
- [ ] The opening explains the problem, context, and reader benefit.
- [ ] The article has a clear learning outcome and logical progression.
- [ ] Specialist terms are explained before use.
- [ ] Each substantial code block has meaningful introduction and follow-up explanation.
- [ ] The prose explains why the approach works and when it is useful.
- [ ] Limitations, assumptions, and relevant trade-offs are stated.
- [ ] The conclusion gives practical takeaways rather than repeating the introduction.
- [ ] Technical prose is 2,000–2,300 words (hard maximum 2,500), excluding code, captions, references and navigation; any exception is justified.
- [ ] Every technical article includes at least one meaningful, language-labelled practical code example.
- [ ] Code validation status is explicit: executed with command/environment, or static-reviewed only.

### Code and accuracy
- [ ] Snippets are syntactically valid and use the correct language label.
- [ ] Imports, setup, versions, environment, and execution context are clear.
- [ ] Commands and links match the current repository/API.
- [ ] Outputs and performance claims are verified or explicitly illustrative.
- [ ] Security and production-readiness claims are appropriately qualified.

### Presentation and navigation
- [ ] HTML is well formed and headings follow the established hierarchy.
- [ ] Shared styles are used; no unnecessary visual redesign was introduced.
- [ ] Images have suitable paths and alt text.
- [ ] Series navigation and cross-links resolve correctly.
- [ ] Metadata, canonical URL, social cards, and homepage entry agree.
- [ ] `data/blogData.json` parses successfully.

### Review integrity
- [ ] No unrelated files or content were changed without reason.
- [ ] Validation performed is accurately reported.
- [ ] Any unexecuted examples or remaining limitations are disclosed.

## 12. What consistency does—and does not—mean

Consistency means a recognisable voice, clear explanations, dependable code formatting, correct navigation, and a predictable reading experience. It does not mean every article must have the same number of sections, the same word count, a fixed code/prose ratio, or the same introductory analogy.

Let the subject determine the structure. Keep the editorial quality constant.
