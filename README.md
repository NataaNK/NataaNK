<p align="center">
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="./assets/tiny-room-dark.svg">
    <source media="(prefers-color-scheme: light)" srcset="./assets/tiny-room-light.svg">
    <img alt="Natalia's AI Studio — Animated Pixel-Art Room with live Madrid weather" src="./assets/tiny-room-dark.svg" width="100%">
  </picture>
</p>

<p align="center">
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="./assets/stats-card-dark.svg">
    <source media="(prefers-color-scheme: light)" srcset="./assets/stats-card-light.svg">
    <img alt="GitHub Stats (public + private)" src="./assets/stats-card-dark.svg" width="49%">
  </picture>
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="./assets/langs-card-dark.svg">
    <source media="(prefers-color-scheme: light)" srcset="./assets/langs-card-light.svg">
    <img alt="Most Used Languages" src="./assets/langs-card-dark.svg" width="49%">
  </picture>
</p>

<p align="center">
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="./assets/streak-card-dark.svg">
    <source media="(prefers-color-scheme: light)" srcset="./assets/streak-card-light.svg">
    <img alt="Contribution Streak & 12-Week Pulse" src="./assets/streak-card-dark.svg" width="100%">
  </picture>
</p>

<p align="center">
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="./assets/activity-graph-dark.svg">
    <source media="(prefers-color-scheme: light)" srcset="./assets/activity-graph-light.svg">
    <img alt="16-Week Contribution Activity Wave" src="./assets/activity-graph-dark.svg" width="100%">
  </picture>
</p>

<p align="center">
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="./assets/snake-dark.svg">
    <source media="(prefers-color-scheme: light)" srcset="./assets/snake-light.svg">
    <img alt="Contribution Snake Animation" src="./assets/snake-dark.svg" width="100%">
  </picture>
</p>

<h1 align="center">Natalia Rodríguez Navarro</h1>

<p align="center">
  <b>AI Engineer</b> — multi-agent systems, generative AI and LLMOps in production<br>
  <sub>AI Center of Excellence, Orange España · Computer Science Engineering, UC3M</sub>
</p>

<p align="center">
  <a href="https://doi.org/10.2139/ssrn.7075310"><img alt="Paper: 10.2139/ssrn.7075310" src="https://img.shields.io/badge/paper-10.2139%2Fssrn.7075310-1F2937?style=flat-square&logo=doi&logoColor=white"></a>
  <a href="https://orcid.org/0009-0005-1199-9424"><img alt="ORCID 0009-0005-1199-9424" src="https://img.shields.io/badge/ORCID-0009--0005--1199--9424-1F2937?style=flat-square&logo=orcid&logoColor=A6CE39"></a>
  <a href="https://www.linkedin.com/in/natalia-rodr%C3%ADguez-navarro-a4a47b298"><img alt="LinkedIn" src="https://img.shields.io/badge/LinkedIn-connect-1F2937?style=flat-square"></a>
  <a href="mailto:nataliarodrigueznavarro24@gmail.com"><img alt="Email" src="https://img.shields.io/badge/email-contact-1F2937?style=flat-square&logo=gmail&logoColor=EA4335"></a>
</p>

---

I build generative-AI systems that run in production, and I came to it from research.
Today I design and ship multi-agent platforms, enterprise RAG and LLMOps tooling on GCP and
Kubernetes at Orange's AI Center of Excellence. Before that I spent a year benchmarking and
optimising deep super-resolution models at UC3M, which became my first-author paper.

What interests me most is how generative systems are evaluated and made reliable:
benchmarking and verification of multimodal models, efficient adaptation under real compute
budgets, and the agentic architectures that carry them into production.

## Research

**Domain-specific evaluation and optimization of deep super-resolution models for streaming film cover restoration**<br>
Rodríguez, N., Patricio, M. Á., Berlanga, A., & Molina López, J. M. (2026)<br>
SSRN preprint, under review — [doi.org/10.2139/ssrn.7075310](https://doi.org/10.2139/ssrn.7075310)

Nine super-resolution architectures — CNN, GAN, transformer, diffusion and graph-based
(Real-ESRGAN, HAT, SwinFIR, DRCT, HMA, IPG, StableSR, AuraSR, WaveMixSR) — evaluated on
*Caratulas100*, a controlled benchmark we introduce that pairs downsampling with realistic
degradations (noise, blur, compression, lighting) and stratifies covers by colour, typography
and composition.

The headline result: **degradation type matters more than image content** for restoration
quality, and Real-ESRGAN gives the best balance of fidelity, perceptual quality and compute.
A second stage on *ConTexto100* compares Optuna tuning, full fine-tuning and LoRA adaptation,
mapping the trade-offs for deployment at scale.

Carried out as an AI Research Assistant in the Applied AI Group (GIAA) at UC3M, under the
UC3M–MasOrange research chair. Code, datasets and benchmark results:
**[CoverSR-Optimization](https://github.com/NataaNK/CoverSR-Optimization)** ·
[project page](https://catedramasmovil.uc3m.es/en/2025/06/22/upscaling-of-old-tv-cover-images/)

Bachelor's thesis, *Upscaling of Old TV Cover Images*, graded 9.1/10.

## What I build at Orange

> [!NOTE]
> This work lives in private enterprise repositories. Repository names, internal architectures
> and business metrics are deliberately omitted here.

**Multi-agent B2B tender platform** — co-led, in production

A ten-service system on GKE that analyses public tender documents and drafts structured
responses across four specialised phases. Google ADK and Deep Agents over LangGraph with
asynchronous PostgreSQL checkpointing, the AG-UI protocol, and a Next.js 15 / React 19 /
CopilotKit front end. I designed and shipped the retrieval phase end to end — Vertex AI Search
with semantic reranking and deterministic filtering — and hardened the platform for production:
async connection pooling, event-loop starvation fixes, container security hardening, and over
2,500 lines of tests.

**Conversational NLP2SQL assistant** — sole author

Natural-language querying over BigQuery, built full-stack on FastAPI and LangGraph with the A2A
protocol and a sidecar SQL-generator agent. Every generated query is validated deterministically
through its AST with sqlglot before execution. Google OAuth 2.0 / PKCE authentication, tracing
through LiteLLM and Langfuse.

**Commercial intelligence pipeline** — sole author

A daily Kubernetes CronJob that extracts public tenders, filters them with an LLM, matches them
to accounts through LLM-guided SQL over BigQuery, and distributes generated summaries via the
Microsoft Graph API.

**Multimodal vision screening** — sole author

Automated validation of field photographs of telecom installations, combining Gemini Flash,
Cloud Vision OCR and an LLM-as-a-judge consensus to reject illegible or non-compliant evidence.
Reached 100% accuracy on its validation benchmark after nine prompt iterations.

**Platform work** — GitOps delivery of six services across dev/staging/prod with Argo CD,
Helm and Helmfile, SOPS + Cloud KMS, Workload Identity, Gateway API and Istio; Terraform
provisioning of Cloud SQL, Memorystore and Secret Manager; multi-model governance and cost
control through LiteLLM virtual keys and Langfuse.

## The numbers behind that

Most of my engineering history is not browsable, so here it is counted, with the scope of each
figure stated.

| Measure | Count | Scope |
|---|---|---|
| Pull requests merged | **210** | all-time — 209 in private repositories, 1 public |
| Pull requests reviewed | **86** | authored by other people, Sep 2025 – Dec 2026 |
| Commits | **245** | my employer's repositories, default branches only — feature-branch work is not counted |
| Production repositories | **4** | infrastructure, Kubernetes platform, data warehouse, BI/AI services |
| Private contributions during 2026 | **471** of 492 | as published on my own contribution graph |

209 of my 210 merged pull requests are in private repositories. The **Pull Shark** achievement
on this profile is at silver tier, which GitHub awards at 128 merged pull requests — so it was
earned almost entirely on work you cannot see. GitHub is attesting to the volume, not me.
The same is true of the green squares below: the contribution graph already publishes the
private counts, day by day.

<p align="center">
  <img alt="Contribution summary" src="https://github-profile-summary-cards.vercel.app/api/cards/profile-details?username=NataaNK&theme=github">
</p>

## Stack

**Languages, frameworks and infrastructure**

[![Core stack](https://skillicons.dev/icons?i=py,ts,js,java,c,cpp,cs,go,r,matlab,html,css,nodejs,react,nextjs,tailwind,fastapi,spring,postgres,redis,docker,kubernetes,gcp,aws,terraform,linux,git,githubactions,grafana,pytorch,tensorflow,sklearn&perline=11)](https://skillicons.dev)

**AI, agents and LLMOps**

![LangGraph](https://img.shields.io/badge/LangGraph-1F2937?style=flat-square)
![LangChain](https://img.shields.io/badge/LangChain-1F2937?style=flat-square&logo=langchain&logoColor=white)
![Google ADK](https://img.shields.io/badge/Google%20ADK-1F2937?style=flat-square)
![Deep Agents](https://img.shields.io/badge/Deep%20Agents-1F2937?style=flat-square)
![Vertex AI](https://img.shields.io/badge/Vertex%20AI-1F2937?style=flat-square&logo=googlecloud&logoColor=white)
![Gemini](https://img.shields.io/badge/Gemini-1F2937?style=flat-square&logo=googlegemini&logoColor=white)
![OpenAI](https://img.shields.io/badge/OpenAI-1F2937?style=flat-square)
![CopilotKit](https://img.shields.io/badge/CopilotKit-1F2937?style=flat-square)
![LiteLLM](https://img.shields.io/badge/LiteLLM-1F2937?style=flat-square)
![Langfuse](https://img.shields.io/badge/Langfuse-1F2937?style=flat-square)
![LangSmith](https://img.shields.io/badge/LangSmith-1F2937?style=flat-square)
![Optuna](https://img.shields.io/badge/Optuna-1F2937?style=flat-square)
![Keras](https://img.shields.io/badge/Keras-1F2937?style=flat-square&logo=keras&logoColor=white)
![sqlglot](https://img.shields.io/badge/sqlglot-1F2937?style=flat-square)
![Pydantic](https://img.shields.io/badge/Pydantic-1F2937?style=flat-square&logo=pydantic&logoColor=white)
![Streamlit](https://img.shields.io/badge/Streamlit-1F2937?style=flat-square&logo=streamlit&logoColor=white)
![Chainlit](https://img.shields.io/badge/Chainlit-1F2937?style=flat-square)

**Data and platform**

![BigQuery](https://img.shields.io/badge/BigQuery-1F2937?style=flat-square&logo=googlebigquery&logoColor=white)
![Airflow](https://img.shields.io/badge/Airflow-1F2937?style=flat-square&logo=apacheairflow&logoColor=white)
![pandas](https://img.shields.io/badge/pandas-1F2937?style=flat-square&logo=pandas&logoColor=white)
![NumPy](https://img.shields.io/badge/NumPy-1F2937?style=flat-square&logo=numpy&logoColor=white)
![Oracle](https://img.shields.io/badge/Oracle-1F2937?style=flat-square)
![Looker Studio](https://img.shields.io/badge/Looker%20Studio-1F2937?style=flat-square)
![Argo CD](https://img.shields.io/badge/Argo%20CD-1F2937?style=flat-square&logo=argo&logoColor=white)
![Helm](https://img.shields.io/badge/Helm-1F2937?style=flat-square&logo=helm&logoColor=white)
![Istio](https://img.shields.io/badge/Istio-1F2937?style=flat-square&logo=istio&logoColor=white)
![Terraform](https://img.shields.io/badge/Terraform-1F2937?style=flat-square&logo=terraform&logoColor=white)

*Concepts rather than tools, so not badged above: multi-agent orchestration, retrieval-augmented
generation, prompt engineering, LLM-as-a-judge evaluation, fine-tuning and LoRA, diffusion models,
GANs, CNNs, transformers, distributed systems and applied cryptography.*

## Experience

**AI Tech Specialist — Data & AI Enablers** · Orange España, AI Center of Excellence<br>
*Sep 2025 – present · Madrid, Spain*

**AI Research Assistant** · Universidad Carlos III de Madrid, Applied AI Group (GIAA)<br>
*Oct 2024 – Jun 2025 · Madrid, Spain — UC3M–MasOrange research chair*

**Software Engineering Intern** · Dynamic Gravity Systems<br>
*Jun 2024 – Sep 2024 · Broomfield, Colorado, USA*
Embedded data logging for airborne, marine and underwater gravimeters, in collaboration with the
Woods Hole Oceanographic Institution — Raspberry Pi, Go, Linux and MATLAB instrument calibration
over serial and 1 PPS signals, plus Java/Spring Boot work on the company's web platform.

## Education

**BSc Computer Science and Engineering** — Universidad Carlos III de Madrid, 2021–2025<br>
Grade 8.23/10. Eight *Matrículas de Honor*, a distinction awarded only for a grade of 9.0 or
above and to at most 5% of the students enrolled in a subject — in Statistics, Data Analysis, Software Engineering,
Distributed Systems, Computer Technology, Cryptography and Computer Security, Computer Networks,
and Writing and Communication Skills.

Languages: Spanish and Catalan (native), English (C1).

---

<sub>Most of the forks on this account are the super-resolution and image-restoration
implementations I read and evaluated while writing the paper above.</sub>
