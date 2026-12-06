# Build a Shop Support Agent with Google ADK

In this workshop you build an AI **agent**: a program that uses an AI model
(Google's Gemini) to answer customers of an online shop called **QuickCart**.

We go slowly. Each step adds **one new idea** and lives on its own git branch.

In **Part 1** we learn what an agent is, using ADK's ready-made chat page.
In **Part 2** we turn it into a production-ready app that runs from our own code.

| Branch | What you learn |
|---|---|
| **Part 1: Agent basics** (we test with ADK's chat page) | |
| `step-00-setup` | Get your computer ready |
| `step-01-simple-agent` | Make your first agent |
| `step-02-tools` | Give the agent a tool (a Python function it can call) |
| `step-03-more-tools` | Add a second tool and let the agent choose |
| `step-04-sub-agents` | Build a team of agents |
| **Part 2: Production ready** (we run the agent from our own code) | |
| `step-05-project-layout` | Organize the code like a real project |
| `step-06-runner` | Run the agent from Python with a Runner |
| `step-07-sessions` | A session is one conversation: the agent remembers what was said |
| `step-08-many-sessions` | Each customer gets their own conversation |
| `step-09-session-state` | State: facts the app remembers, like the customer's name |
| `step-10-tools-update-state` | Tools that save facts to state |
| `step-11-saved-sessions` | Keep conversations after a restart |
| `step-12-service` | Put the Runner and sessions in one place |
| `step-13-api` | Serve the agent as an HTTP API |
| `step-14-tests` | Test everything without calling the model |
| `step-15-evals` | Check how well the agent behaves, with evals |

To move to a step:

```bash
git checkout step-01-simple-agent
```

---

## Step 00: Setup

In this step you don't write any code. You install everything and check that it works.

### You need

- **Python 3.10 or newer**: check with `python3 --version` (on Windows: `python --version`). [Download Python](https://www.python.org/downloads/)
- **Git**: to switch between steps
- **A Gemini API key**: a password that lets your code use Gemini. Get one free at [Google AI Studio](https://aistudio.google.com/apikey)

### 1. Create a virtual environment

A *virtual environment* is a private box for this project's Python libraries,
so they don't mix with other projects on your computer. Open a terminal in this folder and run:

**macOS / Linux**

```bash
python3 -m venv .venv
source .venv/bin/activate
```

**Windows (PowerShell)**

```powershell
python -m venv .venv
.venv\Scripts\Activate.ps1
```

When it's active, your terminal prompt starts with `(.venv)`.

> 💡 Every time you open a **new** terminal, activate it again with the second command.
> You only create it (`-m venv`) once.

### 2. Install the libraries

```bash
pip install -r requirements.txt
```

This installs **ADK** (Google's Agent Development Kit) and its helpers into `.venv`.

### 3. Add your API key

Make your own copy of the settings file:

```bash
cp .env.example .env        # Windows: copy .env.example .env
```

Open `.env` in your editor and replace `paste-your-key-here` with your key:

```dotenv
GOOGLE_API_KEY=AIza...your-key...
```

> ⚠️ Your key is secret, like a password. `.env` is never uploaded to git, so it stays on your computer.

### 4. Check that everything works

```bash
python scripts/verify_setup.py
```

You're ready when every line has a green tick:

```text
✅ Python 3.12.x (need 3.10+)
✅ google-adk 2.x installed
✅ .env file exists
✅ GOOGLE_API_KEY is set
✅ Gemini answered using gemini-3.8-flash: 'ready'
```

### Something went wrong?

| You see                                     | Try this                                                                                       |
| ------------------------------------------- | ---------------------------------------------------------------------------------------------- |
| `google-adk installed` ❌                 | Is your prompt showing `(.venv)`? Activate it, then run `pip install -r requirements.txt`. |
| `.env file exists` ❌                     | You skipped step 3. Run `cp .env.example .env` (Windows: `copy .env.example .env`).        |
| `API key not valid`                       | Copy the key again. Make sure there are no spaces or quotes around it.                         |
| `429 RESOURCE_EXHAUSTED`                  | Too many requests on the free plan. Wait one minute and try again.                             |
| `python3: command not found`              | On Windows, use `python` instead of `python3`.                                             |
| `Activate.ps1 cannot be loaded` (Windows) | Run `Set-ExecutionPolicy -Scope CurrentUser RemoteSigned` once, then try again.              |

### Next step

```bash
git checkout step-01-simple-agent
```

---

## Step 01: Your first agent

In this step you meet your first agent. It's only a few lines of Python.

### New files

```text
shop_agent/
├── __init__.py   # tells Python "this folder is a package"
└── agent.py      # our agent lives here
```

### The code

Open [`shop_agent/agent.py`](shop_agent/agent.py):

```python
from google.adk.agents import Agent

root_agent = Agent(
    name="shop_agent",
    model="gemini-3.8-flash",
    instruction="""
You are a friendly customer support assistant for QuickCart, an online shop.
Answer the customer's questions politely and keep your replies short.
If you don't know something, say so. Never make up order details.
""",
)
```

An agent needs just three things:

| Part | Meaning |
|---|---|
| `name` | The agent's name. Use lowercase letters and `_`, no spaces. |
| `model` | Which Gemini model does the thinking. |
| `instruction` | Plain English telling the agent who it is and how to behave. |

Why is it called `root_agent`? ADK looks for a variable with exactly this name.
Later, when we have several agents, the *root* agent is the one the customer talks to first.

### Run it

Make sure your virtual environment is active (your prompt starts with `(.venv)`), then start ADK's chat page:

```bash
adk web
```

1. Open http://localhost:8000 in your browser.
2. Choose **shop_agent** in the menu at the top left.
3. Type a message and press Enter.

To stop the server, go back to the terminal and press `Ctrl+C`.

> 💡 You can also chat in the terminal: `adk run shop_agent` (type `exit` to quit).

### Try these messages

| Type this | What to notice |
|---|---|
| `Hi! What can you help me with?` | The agent introduces itself as QuickCart support. |
| `Where is my order ORD-1001?` | It says it can't check. The agent has **no way to see orders yet**. In step 02 we fix that with a *tool*. |
| `What is the capital of France?` | It answers, even though this isn't about shopping. |

### Exercise

Make the agent stay on topic.

1. Add this line to the end of the `instruction`:
   ```text
   Only answer questions about QuickCart and shopping. Politely refuse anything else.
   ```
2. Stop the server (`Ctrl+C`), start it again (`adk web`) and click **+ New Session**.
3. Ask `What is the capital of France?` again. What changed?

You just changed how the agent behaves **without writing any new code**, only by changing its instruction.

### What you learned

- An agent is a **model** plus an **instruction**.
- ADK finds your agent through the `root_agent` variable.
- `adk web` gives you a chat page to test your agent.

### Next step

```bash
git checkout step-02-tools
```
