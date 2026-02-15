# Style Reference: Published Posts

This file contains excerpts from published posts to serve as a style reference during reviews. The agent should compare draft writing against these examples.

## Example: "Homelab Infrastructure Overview" (2025-08-18)

**Frontmatter:**
```yaml
---
title: "Homelab Infrastructure Overview"
date: 2025-08-18 07:34:14 -0400
categories: [homelab]
tags: [kubernetes, infrastructure, homelab, data-engineering]
---
```

**Opening (motivation-first pattern):**
> I enjoy learning new technologies, partially to satiate my own curiosity but also to make myself a better t-shaped professional. Over the years I have dabbled in many things: Learning programming, infrastructure as code, data engineering, etc. In January of 2025 I started to learn about Kubernetes, an open source system for automating and managing containerized applications. In this I saw an opportunity to have a playground where I can string all of these skills together, own the whole process and get into the weeds where learning happens.

**Key style traits visible here:**
- First-person throughout
- Explains motivation before technical content
- Links to external concept (t-shaped professional) for context
- Conversational but informative

**Technical section pattern:**
> At present I am running K3S. It's light-weight which is ideal for my resource limited setup, is easy to install, and is a more streamlined experience compared to some other options. Later I'll likely switch to Talos to make it simpler to re-deploy the cluster from scratch. Just need to run those ethernet cables...

**Key traits:**
- Names tools with brief justification for the choice
- Acknowledges future plans honestly
- Casual aside at the end ("Just need to run those ethernet cables...")

**Brevity acknowledgment pattern:**
> I'm skipping details for the sake of brevity, but the general flow of how the cluster and applications are deployed is as follows:

**Enthusiastic closing:**
> This really opens the door to build and deploy much more robust applications. I can now write an application, containerize it, then deploy that image to my cluster, all largely automated. Just as important, it's all version controlled so you can see what changed, when, and hopefully get to why. How cool is that?

**Key traits:**
- Forward-looking excitement
- Explains the value proposition clearly
- Ends on an engaging rhetorical question
