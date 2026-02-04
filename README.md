# MCP-Persona

**Benchmarking LLM Agents on Personalized MCP Tools,
Context and Tasks**
<!-- > 📄 [Paper Url]() -->


## 📝 Introduction

**MCP-Persona** is a benchmark for evaluating agent performance
on real-world, **personalized** MCP tools and tasks.

  <p align="center">
    <img src="assets/mcppersona.jpg" alt="Server collection" width="600"/>
  </p>

### 🌐 Key Features

* 📊 **Simulated tools with stateful contexts:** We build a simulated environments so that the tool operations remain stable and secure  

  <p align="center">
    <img src="assets/exampleworkflow.jpg" alt="Example workflow for solving a task related to Lark MCP" width="600"/>
  </p>

* 🧩 **More focus on complex personalized MCPs** comparing to previous benchmarks  

  <p align="center">
    <img src="assets/comparisontable.jpg" alt="Comparision with previous benchmarks" width="600"/>
  </p>




## 📂 Datasets

| Category           | Path                       | Description                                                                 |
| ------------------ | -------------------------- | --------------------------------------------------------------------------- |
| 📋 Tasks           | `./data/tasks`             | Benchmark-generated task data; the set of questions/tasks used to evaluate agents. |
| 🔧 Simulated Tools | `./data/simulated_tools`   | Simulated pycode tools that emulate MCP server behavior with stateful context. |
| 📐 Context schema  | `./data/context_schema/`   | Schema definitions for filling user/context state (e.g. Lark, Xiaohongshu). |
| 💻 Source code     | `./src/`                   | Core scripts for building and deploying simulated MCP servers.               |
| 🧪 Evaluation code | `./eval/`                   | Scripts for running benchmark evaluation (checkpoint and execution).         |



## 🛠️ Installation

```bash
git clone https://github.com/<your-org>/MCP-Persona.git
cd MCP-Persona
pip install -r requirements.txt
```
