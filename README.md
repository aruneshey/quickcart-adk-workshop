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

---

## Step 02: Give the agent a tool

In step 01, the agent couldn't check orders. It only knows what the model learned in training,
and it has never seen QuickCart's orders. In this step we give it a **tool**.

A **tool** is a normal Python function that the agent is allowed to call.
The agent decides *when* to call it; your Python code does the actual work.

### What changed

Only [`shop_agent/agent.py`](shop_agent/agent.py). It now has three parts.

**1. Some pretend data.** A real shop would use a database; we use a Python dictionary:

```python
ORDERS = {
    "ORD-1001": {"item": "Wireless earbuds", "status": "shipped", "arrives": "Friday"},
    "ORD-1002": {"item": "Phone case", "status": "delivered"},
    "ORD-1003": {"item": "Smartwatch", "status": "being packed"},
}
```

**2. The tool: a function.**

```python
def get_order_status(order_id: str) -> dict:
    """Looks up the status of a customer's order.

    Args:
        order_id: The order number, for example "ORD-1001".

    Returns:
        The item and its status, or an error if the order doesn't exist.
    """
    order = ORDERS.get(order_id.upper())
    if order is None:
        return {"error": f"There is no order with the number {order_id}."}
    return order
```

The agent can't see your code. It only sees the function's **name**, its **inputs**
(`order_id: str`) and its **docstring** (the text in `"""triple quotes"""`).
That's how it knows what the tool does and when to use it, so write the docstring for the agent to read.

The tool **returns** an error message instead of crashing when the order doesn't exist.
The agent reads that message and explains it to the customer.

**3. The agent gets the tool.**

```python
root_agent = Agent(
    ...
    instruction="""
...
To check an order, use the get_order_status tool.
If the customer hasn't told you their order number, ask for it.
""",
    tools=[get_order_status],   # ← new
)
```

Note: we write `get_order_status` **without** `()`. We hand the agent the function itself;
the agent calls it later, when it needs to.

### How it works

```text
Customer:  "Where is ORD-1001?"
   │
   ▼
Agent thinks: "I need order data, I'll call get_order_status"
   │
   ▼
Python runs:  get_order_status("ORD-1001")
              → {"item": "Wireless earbuds", "status": "shipped", "arrives": "Friday"}
   │
   ▼
Agent answers: "Your wireless earbuds have shipped and arrive on Friday!"
```

### Run it

```bash
adk web
```

Open http://localhost:8000, choose **shop_agent**, and start a **new session**.

### Try these messages

| Type this | What to notice |
|---|---|
| `Where is my order?` | No order number, so the agent asks for it. |
| `ORD-1001` | The agent calls the tool. In the chat you'll see a small **get_order_status** box: that's the tool call. Click it to see what went in and what came back. |
| `and ord-1003?` | Lowercase works too, because the tool uses `.upper()`. |
| `What about ORD-9999?` | The tool returns an error and the agent explains it politely. |

### Exercise

1. **Add an order.** Add a new line to `ORDERS`:
   ```python
   "ORD-1004": {"item": "Laptop bag", "status": "shipped", "arrives": "Monday"},
   ```
   Restart `adk web` (`Ctrl+C`, then `adk web`), start a new session, and ask about `ORD-1004`.
2. **Take the tool away.** Delete the line `tools=[get_order_status],` and restart.
   Ask about `ORD-1001` again. What does the agent say now? Put the line back afterwards.

### What you learned

- A **tool** is a Python function the agent can call.
- The agent decides when to call it by reading the function's **name, inputs and docstring**.
- Tools return a **dictionary**, including a friendly error when something is wrong.
- You give an agent tools with `tools=[...]`.

### Next step

```bash
git checkout step-03-more-tools
```

---

## Step 03: More tools, and the agent chooses

Customers don't only ask about orders. They also ask *"How much is it?"* or *"Is it in stock?"*.
In this step we add a **second tool** for products. Now the agent has to **choose** which tool fits each question.

### What changed

Still only [`shop_agent/agent.py`](shop_agent/agent.py).

**1. A product catalogue** next to the orders:

```python
PRODUCTS = {
    "wireless earbuds": {"price": 59, "in_stock": True, "about": "8 hours of battery, sweat-resistant."},
    "phone case": {"price": 19, "in_stock": True, "about": "Soft silicone, fits phones up to 6.7 inches."},
    "smartwatch": {"price": 249, "in_stock": False, "about": "Waterproof, tracks heart rate and sleep."},
}
```

**2. A second tool**, built just like the first one:

```python
def get_product_info(product_name: str) -> dict:
    """Looks up a product's price (in dollars), whether it is in stock, and what it does.

    Args:
        product_name: The product's name, for example "smartwatch".

    Returns:
        The product's details, or an error and the list of products we sell.
    """
    product = PRODUCTS.get(product_name.lower())
    if product is None:
        return {
            "error": f"We don't sell {product_name}.",
            "products_we_sell": list(PRODUCTS),
        }
    return product
```

When a product isn't found, the tool also sends back the list of products we *do* sell,
so the agent can suggest something useful.

**3. The agent gets both tools**, and one more line in its instruction:

```python
    instruction="""
...
For questions about a product (price, stock, features), use the get_product_info tool.
""",
    tools=[get_order_status, get_product_info],   # ← now two tools
```

### How the agent chooses

Nobody writes `if "price" in message: ...`. The agent reads the **docstring** of every tool
and picks the one that matches the question:

| Question | Tool the agent picks |
|---|---|
| "How much are the wireless earbuds?" | `get_product_info` |
| "Where is my order ORD-1003?" | `get_order_status` |
| "I ordered ORD-1001. Is that item sweat-resistant?" | **both**, one after the other |

The last question is the interesting one. The agent first calls `get_order_status("ORD-1001")`,
learns the item is *Wireless earbuds*, then calls `get_product_info("Wireless earbuds")`.
It plans the steps by itself.

### Run it

```bash
adk web
```

Open http://localhost:8000, choose **shop_agent**, and start a **new session**.

### Try these messages

| Type this | What to notice |
|---|---|
| `How much are the wireless earbuds?` | The **get_product_info** tool is called. |
| `Is the smartwatch in stock?` | Same tool, different question. |
| `Where is my order ORD-1003?` | Now **get_order_status** is called. |
| `Do you sell laptops?` | The tool says no, and the agent lists what we do sell. |
| `I ordered ORD-1001. Is that item sweat-resistant?` | **Two** tool calls for one question. Click each box to see the input and output. |

### Exercise

1. **Add a product.** Add a line to `PRODUCTS`:
   ```python
   "laptop bag": {"price": 39, "in_stock": True, "about": "Fits laptops up to 15 inches, water-resistant."},
   ```
   Restart `adk web`, start a new session and ask `Do you sell laptop bags?`.
   *(Hint: you may need to ask for "laptop bag", the exact name. Why do you think that is?)*
2. **See why the docstring matters.** In `get_product_info`, change the first docstring line to
   `"""Does something."""`. Restart and ask `How much is the phone case?`.
   Does the agent still pick the right tool? Put the docstring back afterwards.

### What you learned

- An agent can have **many tools**. List them all in `tools=[...]`.
- The agent **chooses** the right tool by reading each tool's name and docstring.
- For some questions, the agent calls **several tools in a row**, using the result of one as the input of the next.

### Next step

```bash
git checkout step-04-sub-agents
```

---

## Step 04: A team of agents

Our one agent now does everything: orders *and* products. That works for a small shop,
but a real support team splits the work between **specialists**. With agents we can do the same:

```text
                 shop_agent  (front desk, no tools)
                /          \
       order_agent        product_agent
   (get_order_status)   (get_product_info)
```

The customer always starts at the **front desk**, `shop_agent`. It doesn't answer order or product
questions itself; it **transfers** each one to the right specialist. Each specialist does one job
and has only the tool it needs.

Why split? Small agents with one job are easier to understand, test and improve.
If product answers are bad, you only change `product_agent`.

### What changed

Only the bottom of [`shop_agent/agent.py`](shop_agent/agent.py). The data and the two tools are the same.

**1. Two specialists.** Each one is a normal agent with one tool:

```python
order_agent = Agent(
    name="order_agent",
    model="gemini-3.8-flash",
    description="Answers questions about the customer's orders: where an order is and when it arrives.",
    instruction="""
You are QuickCart's order specialist. Keep replies short and friendly.
Use the get_order_status tool to check an order. Never guess.
If the customer hasn't told you their order number, ask for it.
If the customer asks about anything that isn't an order, transfer back to shop_agent.
""",
    tools=[get_order_status],
)
```

`product_agent` looks the same, with `get_product_info`.

**2. A new field: `description`.** The front desk reads each specialist's `description`
to decide who should get a question, just as an agent reads a tool's docstring to pick a tool.

**3. The front desk gets a team with `sub_agents`:**

```python
root_agent = Agent(
    name="shop_agent",
    ...
    sub_agents=[order_agent, product_agent],   # ← new
)
```

Notice that `shop_agent` has **no tools** any more. It only routes.

### How a transfer works

When the front desk decides a specialist should answer, it calls a special built-in tool,
`transfer_to_agent`. ADK adds this tool for you as soon as an agent has `sub_agents`.

```text
Customer:    "Where is my order ORD-1001?"
shop_agent:  transfer_to_agent → order_agent
order_agent: get_order_status("ORD-1001")
order_agent: "Your wireless earbuds have shipped and arrive on Friday!"
```

**Important:** after a transfer, the customer's **next** message goes straight to the
specialist who answered last, not to the front desk. That's why each specialist has this line:

```text
If the customer asks about anything that isn't an order, transfer back to shop_agent.
```

Without it, `order_agent` would try to answer product questions too, and it has no product tool.
With it, a change of topic goes back to the front desk:

```text
Customer:      "How much is the smartwatch?"
order_agent:   transfer_to_agent → shop_agent      (not my job)
shop_agent:    transfer_to_agent → product_agent
product_agent: get_product_info("smartwatch")
product_agent: "The smartwatch is $249, but it's out of stock."
```

### Run it

```bash
adk web
```

Open http://localhost:8000, choose **shop_agent**, and start a **new session**.
Each reply now shows **which agent** wrote it.

### Try these messages, in one session

| Type this | What to notice |
|---|---|
| `Hi!` | `shop_agent` answers by itself. |
| `Where is my order ORD-1001?` | A **transfer_to_agent** box, then `order_agent` answers. |
| `How much is the smartwatch?` | `order_agent` hands back, and `product_agent` answers. |
| `I ordered ORD-1003. Is that item waterproof?` | Both specialists help, one after the other. |
| `What's the capital of France?` | The front desk politely says no. |

### Exercise

1. **See the hand-back bug.** In `order_agent`'s instruction, delete the line
   *"If the customer asks about anything that isn't an order, transfer back to shop_agent."*
   Restart, start a new session, ask `Where is ORD-1001?` and then `How much is the smartwatch?`.
   Who answers the second question, and is the answer right? Put the line back afterwards.
2. **Make the description vague.** Change `product_agent`'s `description` to `"A helpful agent."`.
   Ask `Is the phone case in stock?`. Does the question still reach the right specialist?

### What you learned

- `sub_agents=[...]` gives an agent a **team**.
- The main agent picks a specialist by reading each one's **`description`**.
- Agents move the conversation with the built-in **`transfer_to_agent`** tool.
- After a transfer, the specialist keeps the conversation, so specialists need a **"transfer back"** rule.

### That's the end of Part 1 🎉

You now know the building blocks: **agents, tools and teams**. So far, ADK's chat page has run
the agent for us. In **Part 2** we stop relying on it and build a production-ready app
that runs the agent from our own code.

### Next step

```bash
git checkout step-05-project-layout
```

---

# Part 2: Production ready

In Part 1 everything lived in one file, and ADK's chat page ran our agent for us.
That's great for learning, but a real app needs more: code that's easy to find and change,
settings that can differ between your laptop and a server, and the agent running inside **our own** program.

We build that one small step at a time.

## Step 05: Organize the code like a real project

`agent.py` has grown to about 100 lines: data, tools and three agents all in one file.
In this step we **move code into separate files**, so each file has one job.

The agent **behaves exactly the same** as in step 04. This is called *refactoring*:
changing how code is organized without changing what it does.

### The new layout

```text
shop_agent/
├── __init__.py
├── agent.py               # the front desk agent + the App
├── config.py              # settings, read from .env
├── data.py                # the pretend database (ORDERS, PRODUCTS)
├── tools/
│   ├── __init__.py        # collects all tools in one place
│   ├── order_tools.py     # get_order_status
│   └── product_tools.py   # get_product_info
└── sub_agents/
    ├── __init__.py
    ├── order_agent.py     # the order specialist
    └── product_agent.py   # the product specialist
```

| If you want to... | ...open this file |
|---|---|
| change the model | `.env` (or `config.py` for the default) |
| add an order or a product | `data.py` |
| fix an order tool | `tools/order_tools.py` |
| fix a product tool | `tools/product_tools.py` |
| add a new kind of tool (e.g. refunds) | a new file in `tools/`, then add it to `tools/__init__.py` |
| change how a specialist behaves | `sub_agents/order_agent.py` or `sub_agents/product_agent.py` |
| change the routing | `agent.py` |

### How the files connect

Files use each other with `import`:

```python
# sub_agents/order_agent.py
from shop_agent.config import MODEL
from shop_agent.tools import get_order_status
```

```python
# agent.py
from shop_agent.sub_agents.order_agent import order_agent
from shop_agent.sub_agents.product_agent import product_agent
```

`from shop_agent.config import MODEL` means *"from the file `shop_agent/config.py`, bring in `MODEL`"*.

### New: a `tools/` folder

A real shop ends up with many tools: orders, products, refunds, accounts…
One big `tools.py` would grow messy, so tools get **their own folder**, with **one file per area**:

```python
# tools/order_tools.py
from shop_agent.data import ORDERS

def get_order_status(order_id: str) -> dict:
    ...
```

`tools/__init__.py` **collects** every tool, so other files don't need to know which file a tool lives in:

```python
# tools/__init__.py
from shop_agent.tools.order_tools import get_order_status
from shop_agent.tools.product_tools import get_product_info
```

That's why the agents can simply write `from shop_agent.tools import get_order_status`.
If we later move a tool to another file, only `tools/__init__.py` changes, not the agents.

### New: settings in `config.py`

Until now, `"gemini-3.8-flash"` was written in three places. Now it's written **once**:

```python
# config.py
load_dotenv(Path(__file__).parent.parent / ".env")

MODEL = os.getenv("GEMINI_MODEL", "gemini-3.8-flash")
```

`os.getenv("GEMINI_MODEL", "gemini-3.8-flash")` means *"use the `GEMINI_MODEL` setting if there is one,
otherwise use `gemini-3.8-flash`"*. Every agent uses `model=MODEL`.

On a server you don't copy a `.env` file. You set **environment variables** instead, and the code doesn't change.
That's why settings belong in the environment, not in the code.

`.env.example` has a new, optional line:

```dotenv
GEMINI_MODEL=gemini-3.8-flash
```

### New: the `App`

At the bottom of `agent.py`, the team is wrapped in an **App**:

```python
app = App(
    name="shop_agent",
    root_agent=root_agent,
    context_cache_config=ContextCacheConfig(),
)
```

- An **App** is the whole application: the root agent plus settings that apply to the whole team.
  `adk web` uses `app` when it finds one, and in the next steps our own code will too.
- `name` must match the folder name, `shop_agent`.
- `context_cache_config` lets Gemini reuse ("cache") the start of each prompt that doesn't change,
  which saves money in a busy app. In step 04 ADK printed a warning that this setting was missing;
  now the warning is gone.

### Run it

Nothing changes for running:

```bash
adk web
```

Try the step 04 messages again. The answers should look the same as before.

### Exercise

1. **Switch the model without touching code.** In your `.env`, set `GEMINI_MODEL=gemini-2.5-flash`.
   Restart `adk web` and chat. Then set it back to `gemini-3.8-flash`.
2. **Add a product in the right place.** Add the laptop bag to `PRODUCTS` in `data.py`:
   ```python
   "laptop bag": {"price": 39, "in_stock": True, "about": "Fits laptops up to 15 inches, water-resistant."},
   ```
   Which files did you have to change? (Answer: only `data.py`.)

### What you learned

- **One job per file** makes code easier to find, change and test.
- **Settings live in the environment** (`.env` on your laptop, environment variables on a server), read in one place: `config.py`.
- An **App** wraps the agent team with settings for the whole application.

### Next step

```bash
git checkout step-06-runner
```

---

## Step 06: Run the agent from your own code

Until now, `adk web` ran our agent. A real app (a website, a mobile app, a help-desk system)
can't use ADK's chat page. It needs to run the agent **from its own code**.
That's the job of a **Runner**.

### New file: `run.py`

```text
run.py          ← new: runs the agent from Python
shop_agent/     (unchanged)
```

Run it with a question:

```bash
python run.py "Where is my order ORD-1001?"
```

You'll see every step the agent takes, not just the answer:

```text
You: Where is my order ORD-1001?

  [shop_agent] calls transfer_to_agent {'agent_name': 'order_agent'}
  [shop_agent] transfer_to_agent returned {'result': None}
  [order_agent] calls get_order_status {'order_id': 'ORD-1001'}
  [order_agent] get_order_status returned {'item': 'Wireless earbuds', 'status': 'shipped', 'arrives': 'Friday'}

order_agent: Your order ORD-1001 for Wireless earbuds has shipped and is scheduled to arrive this Friday!
```

### The code, step by step

Open [`run.py`](run.py). The important part is the `ask` function:

**1. A session service: a place to keep conversations**

```python
session_service = InMemorySessionService()
```

"In memory" means conversations are kept in the computer's memory while the program runs.
We look at sessions properly in step 07.

**2. The Runner**

```python
runner = Runner(app=app, session_service=session_service)
```

The **Runner** is the engine. You give it our `App` (from step 05), and it does all the work
`adk web` used to do: it calls the model, runs the tools and moves the conversation between agents.

**3. A session for this conversation**

```python
session = await session_service.create_session(app_name=app.name, user_id=USER_ID)
```

Every message belongs to a **session** (one conversation) of one **user**.

**4. The message**

```python
message = types.Content(role="user", parts=[types.Part(text=question)])
```

Gemini expects messages in this shape: who sent it (`role="user"`) and its contents (`parts`).

**5. Run it and read the events**

```python
async for event in runner.run_async(user_id=USER_ID, session_id=session.id, new_message=message):
    ...
```

The Runner doesn't return one answer. It gives back **events**, one at a time, as things happen:
a tool call, a tool result, a transfer, and finally the answer.
For each event we check what it is:

| Code | Meaning |
|---|---|
| `event.author` | Which agent this event came from |
| `event.get_function_calls()` | Tools the agent wants to call |
| `event.get_function_responses()` | What those tools returned |
| `event.is_final_response()` | `True` for the answer the customer should see |

### Why `async` and `await`?

Talking to Gemini takes time, because the question travels over the internet.
`async` / `await` let Python wait for that **without freezing**, so later a server can help many
customers at the same time. For now, remember three rules:

- A function that uses `await` must be an `async def` function.
- `async for` loops over things that arrive one at a time, like our events.
- `asyncio.run(ask(question))` starts the async code from a normal script.

### Try it

```bash
python run.py "Hi!"
python run.py "How much is the smartwatch?"
python run.py "Do you sell laptops?"
python run.py "Where is my order ORD-9999?"
```

For each one, look at the lines before the answer. Which agents were involved? Which tools ran?

`adk web` still works too. It's a handy way to look at your agent while you develop.

### Exercise

1. **Only the answer.** Real customers don't want to see tool calls. Make a copy of `run.py` called
   `run_quiet.py` and remove the two `for` loops that print tool calls and results.
   Run it. Now it looks like a real chat reply.
2. **Two questions, one conversation?** Run these two commands one after the other:
   ```bash
   python run.py "Where is my order ORD-1001?"
   python run.py "When does it arrive?"
   ```
   Does the agent know which order *"it"* means in the second command? Why not?
   (Hint: each run creates a **new** session service and a **new** session. That's step 07.)

### What you learned

- A **Runner** runs your `App` from your own code, with no `adk web` needed.
- The Runner needs a **session service** and a **session** (one conversation of one user).
- The Runner streams **events**: tool calls, tool results, transfers and the final answer.
- `async` / `await` let Python wait for the model without freezing.

### Next step

```bash
git checkout step-07-sessions
```

---

## Step 07: A session is one conversation

In step 06's exercise, the agent forgot your first question: every `python run.py`
started a **new** session. A real chat needs the agent to remember what was said.
In this step we keep **one session** for the whole chat.

### New file: `chat.py`

```text
chat.py         ← new: a chat in the terminal, all in one session
run.py          (unchanged: one question, then exit)
shop_agent/     (unchanged)
```

Start it:

```bash
python chat.py
```

```text
QuickCart support. Type /history to see the session, or quit to stop.

You: Where is my order ORD-1001?
order_agent: Your order for the wireless earbuds (ORD-1001) has shipped and is scheduled to arrive this Friday!

You: When does it arrive?
order_agent: It is scheduled to arrive this Friday!

You: What did I ask you first?
order_agent: You first asked, "Where is my order ORD-1001?"
```

The agent knows that *"it"* means order ORD-1001, because both messages are in the **same session**.

### What is a session?

A **session** is one conversation between one user and the app. It stores every **event**:
each message, each transfer, each tool call and each answer.

Before each answer, the Runner sends the session's events to the model as the
**conversation history**. That's how the agent "remembers": it rereads the conversation every time.

Type `/history` in the chat to see what our session holds:

```text
--- Session 'chat-1' has 10 events ---
  user: Where is my order ORD-1001?
  shop_agent called transfer_to_agent
  transfer_to_agent returned a result
  order_agent called get_order_status
  get_order_status returned a result
  order_agent: Your order for the wireless earbuds (ORD-1001) has shipped and is scheduled to arrive this Friday!
  user: When does it arrive?
  order_agent: It is scheduled to arrive this Friday!
  ...
```

### The code: what's different from `run.py`

**1. Fixed IDs.** Every message uses the same user and the same session:

```python
USER_ID = "student"
SESSION_ID = "chat-1"
```

**2. Create the session once**, before the chat starts, not once per message:

```python
await session_service.create_session(app_name=app.name, user_id=USER_ID, session_id=SESSION_ID)
```

**3. A loop.** We keep asking for messages until you type `quit`.
One Runner and one session service serve the whole chat:

```python
while True:
    question = input("\nYou: ").strip()
    ...
    print(await ask(runner, question))
```

**4. `ask()` returns only the answer**, and also handles errors.
If something goes wrong, ADK puts the reason in `event.error_message`, and we show it instead of staying silent:

```python
if event.error_message:
    answer = f"Something went wrong: {event.error_message}"
```

**5. Reading a session back.** `/history` uses `get_session` to load the stored session and print its events:

```python
session = await session_service.get_session(app_name=app.name, user_id=USER_ID, session_id=SESSION_ID)
for event in session.events:
    ...
```

### Try it

1. Ask about an order, then ask a follow-up that uses *"it"*.
2. Ask about the smartwatch, then *"and is it in stock?"*.
3. Type `/history` after each answer. Watch the list of events grow.

### Exercise

1. **Where is the session stored?** Ask a question, type `quit`, then start `python chat.py` again.
   Ask *"What did I ask you before?"*. The agent doesn't know. Why?
   (Hint: look at the name `InMemorySessionService`. When the program stops, its memory is gone.
   We fix this in step 11.)
2. **Count the events.** After each answer, how many events did one question add?
   Why does an order question add more events than *"Hi!"*?

### What you learned

- A **session** is one conversation. It stores every **event**.
- Reuse the **same session ID** for every message, and the agent remembers the conversation.
- The Runner sends the session's history to the model before each answer.
- `get_session` loads a session so you can look inside it.
- `InMemorySessionService` forgets everything when the program stops.

### Next step

```bash
git checkout step-08-many-sessions
```

---

## Step 08: Each customer gets their own conversation

A real shop has many customers, and one customer can have many conversations.
In step 07 everything went into one fixed session called `chat-1`.
In this step **each customer** gets **their own sessions**, and you can start a new one.

### What changed

```text
chat.py         ← changed: asks your name, and can start and switch conversations
run.py          (unchanged)
shop_agent/     (unchanged)
```

```bash
python chat.py
```

```text
Your name: alice
(Started a new conversation: 60dd36bd-cdb4-4806-8032-d2b13bdcbfbb)
QuickCart support. Commands: /new  /sessions  /switch N  /history  quit

You: Where is ORD-1001?
order_agent: Your order for Wireless earbuds (ORD-1001) has shipped and is scheduled to arrive this Friday!

You: /new
(Started a new conversation: 63b96938-ca4f-46fe-8f09-7ec61d56a037)

You: What did I just ask you?
shop_agent: I'm sorry, but I can only assist with questions regarding QuickCart orders and products.

You: /sessions
  1. 60dd36bd-cdb4-4806-8032-d2b13bdcbfbb
  2. 63b96938-ca4f-46fe-8f09-7ec61d56a037  <- you are here

You: /switch 1
(Switched to conversation 60dd36bd-cdb4-4806-8032-d2b13bdcbfbb)

You: What did I just ask you?
order_agent: You asked: "Where is ORD-1001?"
```

The new conversation knew nothing about ORD-1001. When we switched back, the agent remembered.
**Each session has its own memory.**

### Two IDs: who, and which conversation

| ID | Means | Example |
|---|---|---|
| `user_id` | **Who** is chatting | `alice` |
| `session_id` | **Which conversation** of that user | `60dd36bd-...` |

ADK finds a session using both IDs (and the app name). Alice can never see Bob's sessions,
because Bob's sessions are stored under a different `user_id`.

### The code

**1. The user ID comes from the person chatting**, not from a constant:

```python
user_id = input("Your name: ").strip().lower() or "student"
```

**2. Let ADK make the session ID.** If you don't pass `session_id`, ADK creates a unique one:

```python
session = await session_service.create_session(app_name=app.name, user_id=user_id)
print(session.id)   # for example 60dd36bd-cdb4-4806-8032-d2b13bdcbfbb
```

**3. List a user's sessions** with `list_sessions` (oldest first):

```python
response = await session_service.list_sessions(app_name=app.name, user_id=user_id)
ids = [session.id for session in response.sessions]
```

**4. `ask()` now takes the user and session** as arguments, so the same function works for any conversation:

```python
async def ask(runner, user_id, session_id, question): ...
```

> In a real app, the `user_id` comes from the login, not from typing a name.
> Here we type it to keep things simple.

### Try it

1. Ask about an order, type `/new`, then ask *"Which order did I ask about?"*.
2. Use `/sessions` and `/switch` to go back. Ask again.
3. Type `/history` in each conversation. Compare them.

### Exercise

1. **Two customers.** Start `python chat.py` as `alice`, ask about ORD-1001 and keep it running.
   Then think: if Bob types `/sessions`, does he see Alice's conversations? Why not?
   (Hint: which argument of `list_sessions` decides whose sessions you get?)
2. **Fixed vs made-up IDs.** Why is it better to let ADK make the session ID than to use `"chat-1"` for everyone?

### What you learned

- `user_id` says **who**; `session_id` says **which conversation**.
- Each session has its own memory. A new session starts empty.
- `create_session` without a `session_id` makes a unique ID.
- `list_sessions` lists one user's sessions.

### Next step

```bash
git checkout step-09-session-state
```

---

## Step 09: State: facts the app remembers

Events are the conversation: everything that was said.
But some things are better kept as plain facts, like *"this customer's name is Alice"*.
In ADK those facts live in the session's **state**.

### What changed

```text
chat.py                       ← changed: puts your name into the state, and adds /state
shop_agent/agent.py           ← changed: the instruction uses {customer_name?}
shop_agent/sub_agents/*.py    ← changed: the same
```

```text
Your name: alice
(Started a new conversation: abc93f41-2308-49fb-a17c-798cce79b8e4)

You: Hi!
shop_agent: Hello Alice! Welcome to QuickCart customer support. I can help with your orders and our products.

You: /state
--- State of conversation abc93f41-2308-49fb-a17c-798cce79b8e4 ---
  customer_name = 'Alice'
---
```

You never told the agent your name in the chat, yet it said *"Hello Alice!"*.

### What is state?

**State** is a dictionary (keys and values) stored inside a session:

```python
{"customer_name": "Alice"}
```

| | Events | State |
|---|---|---|
| What | Everything that happened, in order | A few facts, by name |
| Example | *"user: Where is ORD-1001?"* | `customer_name = "Alice"` |
| Grows | With every message | Only when something sets a key |

### The code

**1. Give a new session some starting state** with `state=`:

```python
initial_state = {"customer_name": name}
session = await session_service.create_session(app_name=app.name, user_id=user_id, state=initial_state)
```

**2. Use the state in an instruction** with curly braces. Before calling the model,
ADK replaces `{customer_name?}` with the value from the state:

```python
instruction="""
You are the front desk of QuickCart's customer support, an online shop.
The customer's name is {customer_name?}. If you know it, greet them by name.
...
"""
```

The model actually sees: *"The customer's name is Alice."*

**Why the `?`** It makes the key **optional**. Without it, ADK stops with an error when the key
is missing, for example in `adk web`, where nobody sets `customer_name`.
With `?`, a missing key just becomes empty text.

**3. Read the state** from the session:

```python
session = await session_service.get_session(app_name=app.name, user_id=user_id, session_id=session_id)
print(session.state)          # {'customer_name': 'Alice'}
```

### Try it

1. Start as `alice` and say *"Hi!"*. Then `/state`.
2. Ask *"What is my name?"*.
3. Type `/new`. The new conversation also knows your name. Why? (Look at `new_session`.)

### Exercise

1. **Add a fact.** Add `"membership": "gold"` to `initial_state`, and add a line to the
   order agent's instruction: *"The customer is a {membership?} member. Gold members get free shipping."*
   Ask *"Do I pay for shipping?"*.
2. **Remove the `?`.** Change `{customer_name?}` to `{customer_name}` and run `adk web`.
   What error do you get? Put the `?` back.

### What you learned

- **State** is a dictionary of facts stored in a session.
- `create_session(..., state={...})` sets the starting state.
- `{key?}` in an instruction is replaced with the value from the state.
- `session.state` lets your code read it.

### Next step

```bash
git checkout step-10-tools-update-state
```

---

## Step 10: Tools that save facts to state

In step 09 **our code** put facts into the state when a session started.
In this step a **tool** saves facts into the state while the chat is running.
Then every agent in the team can use them.

### The problem

```text
You: Where is my order ORD-1003?
order_agent: Your Smartwatch (ORD-1003) is being packed.

You: Is that item waterproof?
```

*"That item"* is the smartwatch, but the product agent has to dig that out of the conversation,
and sometimes it guesses wrong. Better: when `get_order_status` finds an order,
it **writes it down** in the state.

### What changed

```text
shop_agent/tools/order_tools.py   ← changed: saves the order into the state
shop_agent/agent.py               ← changed: uses {last_order_item?}
shop_agent/sub_agents/*.py        ← changed: use {last_order_id?} and {last_order_item?}
```

```text
You: Where is my order ORD-1003?
order_agent: Your Smartwatch (ORD-1003) is currently being packed.

You: /state
--- State of conversation b7a42a98-76b1-4ef3-b0c5-026f6c97fb88 ---
  customer_name = 'Alice'
  last_order_id = 'ORD-1003'
  last_order_item = 'Smartwatch'
---

You: Is that item waterproof?
product_agent: Yes, Alice, the smartwatch is waterproof!

You: And when will my order arrive?
order_agent: Your order ORD-1003 is currently being packed, so an exact delivery date isn't available just yet.
```

### The code

**1. Ask ADK for the tool context.** Add a parameter named exactly `tool_context`:

```python
from google.adk.tools import ToolContext

def get_order_status(order_id: str, tool_context: ToolContext) -> dict:
```

ADK fills in `tool_context` itself. The model never sees this parameter: it still only
gives `order_id`. (It isn't in the docstring's `Args` for the same reason.)

**2. Write to the state** like a dictionary:

```python
    tool_context.state["last_order_id"] = order_id.upper()
    tool_context.state["last_order_item"] = order["item"]
    return order
```

ADK saves these changes into the session together with the tool's result.

**3. Read them in the instructions**, like in step 09:

```python
# product_agent
The item in the customer's last order: {last_order_item?}.
If they ask about "my item" or "that item", look up that product.
```

```python
# order_agent
The last order the customer asked about: {last_order_id?}.
If they say "my order" without a number, use that one. If there is none, ask for the number.
```

### Who writes to the state?

| Who | When | Example |
|---|---|---|
| Your code | When the session is created (step 09) | `customer_name` |
| A tool | While the chat runs (this step) | `last_order_id`, `last_order_item` |

### Try it

1. Ask *"Where is my order ORD-1003?"*, then type `/state`.
2. Ask *"Is that item waterproof?"* and *"How much does it cost?"*.
3. Ask *"When will my order arrive?"* with no number.
4. Start a `/new` conversation and type `/state`. The order facts are gone. Why?

### Exercise

1. **Save only good results.** Ask about `ORD-9999` (it doesn't exist), then type `/state`.
   Was anything saved? Find the line in `get_order_status` that makes sure of that.
2. **Count lookups.** Make `get_product_info` also take `tool_context`, and keep a count:
   `tool_context.state["products_looked_up"] = tool_context.state.get("products_looked_up", 0) + 1`.
   Ask about two products and check `/state`.

### What you learned

- A tool gets the session through a `tool_context: ToolContext` parameter.
- `tool_context.state[...] = ...` saves a fact into the session's state.
- Facts saved by one agent's tool can be used by **every** agent's instruction.
- The model never sees the `tool_context` parameter.

### Next step

```bash
git checkout step-11-saved-sessions
```

---

## Step 11: Keep conversations after a restart

Until now we used `InMemorySessionService`. It keeps sessions in the computer's memory,
so when `chat.py` stops, **every conversation is gone**. A real shop can't forget its
customers every time the program restarts.

In this step we save sessions in a **database file** instead.

### What changed

```text
chat.py               ← changed: uses SqliteSessionService, and continues your last conversation
shop_agent/config.py  ← changed: SESSIONS_DB, the name of the database file
.env.example          ← changed: SESSIONS_DB=sessions.db (optional)
sessions.db           ← created when you first run chat.py (git ignores it)
```

```text
$ python chat.py
Your name: alice
(Started a new conversation: 3a09fbb5-8479-4de3-a59c-e77c88e26cd5)

You: Where is my order ORD-1001?
order_agent: Hi Alice! Your order for the wireless earbuds (ORD-1001) has shipped and is scheduled to arrive this Friday.

You: quit
Bye!

$ python chat.py
Your name: alice
(Welcome back! Continuing conversation 3a09fbb5-8479-4de3-a59c-e77c88e26cd5. Type /new for a fresh one.)

You: When does it arrive?
order_agent: It is scheduled to arrive this Friday!
```

The program stopped and started again, and the agent still knew which order *"it"* was.

### What is SQLite?

**SQLite** is a small database that lives in **one file** (`sessions.db`).
It needs no server and nothing to install: Python can use it, and ADK already includes
what it needs. It is great for learning and for small apps.

### The code

**1. Swap the session service.** This is the only change the Runner needs:

```python
from google.adk.sessions.sqlite_session_service import SqliteSessionService

session_service = SqliteSessionService(db_path=SESSIONS_DB)   # "sessions.db"
runner = Runner(app=app, session_service=session_service)
```

Everything else (`create_session`, `get_session`, `list_sessions`, state) works exactly the same.
That's the point of a **session service**: the Runner doesn't care *where* sessions are kept.

**2. The file name lives in the config**, so production can change it without touching code:

```python
# shop_agent/config.py
SESSIONS_DB = os.getenv("SESSIONS_DB", "sessions.db")
```

**3. Welcome back.** When you start, we look for your conversations, and continue the newest one:

```python
ids = await list_session_ids(session_service, user_id)
if ids:
    session_id = ids[-1]  # sessions are listed oldest first
else:
    session_id = await new_session(session_service, user_id, name)
```

**4. Type hints use `BaseSessionService`**, the parent of every session service.
Our functions now work with in-memory, SQLite, or any other session service.

### Session services in ADK

| Service | Where sessions are kept | Good for |
|---|---|---|
| `InMemorySessionService` | In memory; gone on restart | Quick tests |
| `SqliteSessionService` | One SQLite file | Learning, small apps |
| `DatabaseSessionService` | A database server like PostgreSQL | Real apps with many users |
| `VertexAiSessionService` | Google Cloud | Apps running on Google Cloud |

### Try it

1. Ask about an order, `quit`, start again with the same name, and ask a follow-up.
2. Type `/state` after the restart. The state was saved too.
3. Start as a different name. You get a new, empty conversation.

### Exercise

1. **Start fresh.** Delete `sessions.db` and run `python chat.py`. What happens?
2. **Another file.** Add `SESSIONS_DB=test_sessions.db` to your `.env`. Run the chat.
   Which file was created? Remove the line afterwards.

### What you learned

- `InMemorySessionService` forgets everything when the program stops.
- `SqliteSessionService` saves sessions (events **and** state) in a file.
- Changing where sessions are kept is a **one-line change**: the Runner works with any session service.
- Settings like the file name belong in the config, read from the environment.

### Next step

```bash
git checkout step-12-service
```

---

## Step 12: Put the Runner and sessions in one place

Look at `chat.py` from step 11 and `run.py` from step 06: both create a Runner, a session
service and a message, and both loop over events. The same code in two places.
Next step we add a web API: that would be a **third** copy.

In this step we move all the ADK work into **one class**, `SupportService`.
Everything else just uses it.

### What changed

```text
service.py      ← new: SupportService, the one place that talks to ADK
chat.py         ← changed: much shorter, only input and printing
run.py          ← changed: uses SupportService too
shop_agent/     (unchanged)
```

```text
          chat.py      run.py      api.py (step 13)
              \          |          /
               \         |         /
                 SupportService          ← service.py
                /               \
            Runner          session service
               |
           shop_agent (the agents)
```

Run it like before. Everything works the same:

```bash
python chat.py
python run.py "Is the smartwatch in stock?"
```

```text
You: Is the smartwatch in stock?

  (tools used: transfer_to_agent, get_product_info)

product_agent: No, the smartwatch is currently out of stock.
```

### The service: `service.py`

| Method | What it does |
|---|---|
| `start_conversation(user_id, customer_name)` | Creates a session (with `customer_name` in the state) and returns its ID |
| `list_conversations(user_id)` | Returns the user's session IDs, oldest first |
| `ask(user_id, session_id, text)` | Sends a message, returns a `Reply` |
| `get_history(user_id, session_id)` | Returns the conversation as a list of `HistoryLine`s |
| `get_state(user_id, session_id)` | Returns the session's state as a dictionary |
| `close()` | Closes the Runner |

**1. Plain results.** `ask()` returns a small **dataclass** instead of printing.
The caller decides what to do with it: print it (chat), or send it as JSON (API, next step):

```python
@dataclass
class Reply:
    agent: str                  # which agent answered
    text: str                   # the answer
    tools_used: list[str] = field(default_factory=list)
```

```python
reply = await service.ask(user_id, session_id, question)
print(f"{reply.agent}: {reply.text}")
```

**2. A clear error.** Asking about a conversation that doesn't exist raises our own error,
not a confusing ADK one. The API will turn it into *"404 Not Found"*:

```python
class ConversationNotFoundError(Exception):
    """Raised when a user asks about a conversation that doesn't exist."""
```

**3. The session service can be swapped.** By default the service saves to SQLite.
`run.py` only asks one question, so it passes an in-memory one instead:

```python
service = SupportService()                                            # chat.py: saved in sessions.db
service = SupportService(session_service=InMemorySessionService())    # run.py: kept in memory
```

Tests (step 14) use the same trick.

### Try it

1. Run `python chat.py` and use every command: `/new`, `/sessions`, `/switch 1`, `/history`, `/state`.
2. Read `chat.py` from top to bottom. Can you find a single ADK import? (There isn't one.)

### Exercise

1. **Add a method.** Add `delete_conversation(user_id, session_id)` to `SupportService`.
   (Hint: `self.session_service.delete_session(app_name=app.name, user_id=..., session_id=...)`.)
   Then add a `/delete` command to `chat.py` that deletes the current conversation and starts a new one.
2. **Find the error.** In a Python shell, call `ask()` with a made-up session ID. Which error do you get?

### What you learned

- A **service** class keeps all the ADK code (Runner, sessions, events) in **one place**.
- The service returns plain data (`Reply`, `HistoryLine`), not printed text.
- Our own `ConversationNotFoundError` makes errors easy to understand and handle.
- Passing the session service in makes the class easy to reuse and to test.

### Next step

```bash
git checkout step-13-api
```

---

## Step 13: Serve the agent as an HTTP API

A terminal chat is fine for us, but customers use a **website** or a **phone app**.
Those apps talk to servers over **HTTP**. In this step we put our service behind an
**HTTP API**, using **FastAPI** (a popular Python web framework).

### What changed

```text
api.py              ← new: the web API, built on SupportService
requirements.txt    ← changed: fastapi and uvicorn
service.py          (unchanged!)
```

`service.py` didn't change at all. That's the payoff of step 12.

Install the new packages (they usually come with google-adk already, but now we list them ourselves):

```bash
pip install -r requirements.txt
```

### Run the server

```bash
uvicorn api:app --reload
```

- `uvicorn` is the **web server**: it listens for HTTP requests.
- `api:app` means *"the variable `app` in the file `api.py`"*.
- `--reload` restarts the server when you save a file. (Use it only while developing.)

Now open **http://127.0.0.1:8000/docs**. FastAPI made a page where you can try every
endpoint with a **Try it out** button.

### The endpoints

| Method | Path | What it does |
|---|---|---|
| `GET` | `/health` | Says the server is running |
| `POST` | `/users/{user_id}/conversations` | Starts a conversation |
| `GET` | `/users/{user_id}/conversations` | Lists a user's conversations |
| `POST` | `/users/{user_id}/conversations/{session_id}/messages` | Sends a message, returns the reply |
| `GET` | `/users/{user_id}/conversations/{session_id}/history` | The conversation's history |
| `GET` | `/users/{user_id}/conversations/{session_id}/state` | The conversation's state |

### Try it with curl

In a **second terminal** (keep the server running in the first):

```bash
# 1. Start a conversation for alice
curl -X POST localhost:8000/users/alice/conversations \
  -H "content-type: application/json" -d '{"customer_name": "Alice"}'
```

```json
{"session_id": "0768eb52-ef0c-48ad-b952-8da339b9267a"}
```

```bash
# 2. Send a message (use your own session_id)
curl -X POST localhost:8000/users/alice/conversations/0768eb52-ef0c-48ad-b952-8da339b9267a/messages \
  -H "content-type: application/json" -d '{"text": "Where is my order ORD-1001?"}'
```

```json
{"agent": "order_agent",
 "text": "Hi Alice! Your order ORD-1001 for Wireless earbuds has shipped and is scheduled to arrive this Friday.",
 "tools_used": ["transfer_to_agent", "get_order_status"]}
```

On Windows PowerShell, use the `/docs` page instead of curl.

### The code

**1. One service for the whole server.** The `lifespan` function runs when the server
starts (before `yield`) and when it stops (after `yield`):

```python
@asynccontextmanager
async def lifespan(app: FastAPI):
    app.state.service = SupportService()
    yield
    await app.state.service.close()
```

**2. Each endpoint gets the service with `Depends`.** FastAPI calls `get_service` for us.
In step 14, tests swap `get_service` for a fake one:

```python
def get_service(request: Request) -> SupportService:
    return request.app.state.service

@app.post("/users/{user_id}/conversations/{session_id}/messages")
async def send_message(user_id: str, session_id: str, body: Message,
                       service: SupportService = Depends(get_service)) -> Reply:
    ...
```

**3. FastAPI checks the input.** A message must have between 1 and 2000 characters.
Anything else is rejected with **422** before our code even runs:

```python
class Message(BaseModel):
    text: str = Field(min_length=1, max_length=2000)
```

**4. Our error becomes a 404.** Remember `ConversationNotFoundError` from step 12?

```python
    try:
        return await service.ask(user_id, session_id, body.text)
    except ConversationNotFoundError as error:
        raise HTTPException(status_code=404, detail=str(error))
```

**5. The `Reply` dataclass becomes JSON** automatically, because the function says it returns a `Reply`.

### HTTP status codes we use

| Code | Means | When |
|---|---|---|
| 200 | OK | Everything worked |
| 201 | Created | A conversation was started |
| 404 | Not Found | That user has no conversation with that ID |
| 422 | Unprocessable | The request body is wrong (for example an empty message) |

> **In a real shop**, the `user_id` would **not** be in the URL, where anyone could change it.
> It would come from the customer's login (for example a token in a header).
> We keep it in the URL so you can see how sessions work.

### Try it

1. Start a conversation in `/docs`, send *"Where is my order ORD-1003?"*, then *"Is that item waterproof?"*.
2. Look at `/history` and `/state` for that conversation.
3. Ask for the same conversation's history with `bob` as the user. What do you get? Why?
4. Send an empty message (`"text": ""`). Which status code do you get?

### Exercise

1. **Add an endpoint.** If you did the step 12 exercise (`delete_conversation`), add
   `DELETE /users/{user_id}/conversations/{session_id}`. Return status code 204.
2. **Restart test.** Start a conversation, stop the server (Ctrl+C), start it again,
   and get the history. Is it still there? Which step made that work?

### What you learned

- An **HTTP API** lets any app (web, mobile) use our agent.
- **FastAPI** turns Python functions into endpoints, checks input, and makes a `/docs` page.
- `uvicorn` is the web server that runs it.
- `lifespan` creates and closes the service once; `Depends` hands it to each endpoint.
- The API is a thin layer: all the real work is still in `SupportService`.

### Next step

```bash
git checkout step-14-tests
```

---

## Step 14: Test everything without calling the model

Before a real shop changes its code, it runs **automated tests**: small programs that
check the code still does what it should. In this step we add tests for every layer we built.

Most tests **don't call Gemini**. That makes them:

- **fast**: all of them run in about a second
- **free**: no API calls
- **reliable**: the model's wording changes, our tools' results don't

### What changed

```text
tests/
  test_tools.py       ← new: the tools (plain Python functions)
  test_agents.py      ← new: how the team is put together
  test_service.py     ← new: SupportService with in-memory sessions
  test_api.py         ← new: the web API with a fake service
  test_live.py        ← new: one real end-to-end test (skipped unless you ask)
requirements-dev.txt  ← new: requirements.txt plus pytest
pytest.ini            ← new: tells pytest where the tests are, and hides library warnings
```

### Run the tests

```bash
pip install -r requirements-dev.txt
pytest
```

```text
............s.............                                               [100%]
25 passed, 1 skipped in 1.40s
```

Each `.` is a passing test. The `s` is the live test, skipped. Want details? Run `pytest -v`.

### What a test looks like

A test is a function whose name starts with `test_`. It uses `assert` to check a fact.
If the fact is false, the test **fails**:

```python
def test_order_found():
    result = get_order_status("ORD-1001", fake_tool_context())
    assert result["item"] == "Wireless earbuds"
    assert result["status"] == "shipped"
```

### How we avoid calling the model

| Layer | File | Trick |
|---|---|---|
| Tools | `test_tools.py` | Tools are plain functions: just call them. A **fake** `tool_context` has only a `state` dictionary. |
| Agents | `test_agents.py` | Only check how the agents are built: names, tools, instructions. |
| Service | `test_service.py` | Use `InMemorySessionService` and only call methods that don't need the model. |
| API | `test_api.py` | Replace the real service with a **fake** one that answers instantly. |

**1. A fake tool context** (`test_tools.py`). The tool only uses `tool_context.state`,
so a simple object with a `state` dictionary is enough:

```python
def fake_tool_context() -> ToolContext:
    return cast(ToolContext, SimpleNamespace(state={}))

def test_order_is_saved_to_state():
    tool_context = fake_tool_context()
    get_order_status("ord-1003", tool_context)
    assert tool_context.state["last_order_id"] == "ORD-1003"
```

(`cast` just tells the type checker *"treat this as a ToolContext"*. It changes nothing when the code runs.)

**2. A fresh service for each test** (`test_service.py`). A pytest **fixture** builds it
before each test and closes it after:

```python
@pytest.fixture
def service():
    service = SupportService(session_service=InMemorySessionService())
    yield service
    run(service.close())

def test_each_user_sees_only_their_own_conversations(service):
    ...
```

This is why step 12 let us pass the session service in.

**3. A fake service for the API** (`test_api.py`). Remember `Depends(get_service)` from step 13?
FastAPI lets tests **override** it:

```python
app.dependency_overrides[get_service] = lambda: FakeService()
client = TestClient(app)

response = client.post("/users/alice/conversations/conv-1/messages", json={"text": "Where is ORD-1001?"})
assert response.status_code == 200
```

`TestClient` sends requests to the API **without starting a server**.

### The live test

`test_live.py` asks Gemini a real question and checks the facts that must be in any good answer:
the order agent answered, it used `get_order_status`, the answer says *Friday*, and the state was saved.

```bash
RUN_LIVE_TESTS=1 pytest tests/test_live.py
```

On Windows PowerShell:

```powershell
$env:RUN_LIVE_TESTS="1"; pytest tests/test_live.py
```

Run it before a release, not after every small change.

> **Where are the warnings?** When ADK talks to Gemini it prints notices like *"this feature is experimental"*.
> They come from the libraries, not from our code, so `pytest.ini` hides them (`filterwarnings`).
> To see them anyway: `pytest -W default`.

### Try it

1. Run `pytest -v` and read the test names. Each one is a sentence about what the app does.
2. **Break something on purpose.** In `shop_agent/data.py`, change ORD-1001's status to `"lost"`.
   Run `pytest`. Which test fails, and what does the message say? Undo the change.
3. Run the live test once.

### Exercise

1. **Test a new product.** Add a product to `PRODUCTS` in `data.py`, and write a test in
   `test_tools.py` that checks its price.
2. **Test your delete.** If you did the steps 12 and 13 exercises, write a test for
   `delete_conversation` in `test_service.py` and one for the `DELETE` endpoint in `test_api.py`.

### What you learned

- Automated tests check the code every time, in about a second.
- Test each layer on its own: tools, agents, service, API.
- **Fakes** and **fixtures** let us test without calling the model.
- `dependency_overrides` swaps the real service for a fake one in API tests.
- Keep a few **live** tests for the real model, and run them on purpose.

### Next step

```bash
git checkout step-15-evals
```

---

## Step 15: Evals: does the agent behave well?

Step 14's tests check **our code**: the tools, the service, the API. They never ask
*"is the agent any good?"*. A change to an instruction could make the agent pick the
wrong specialist, and every test would still pass.

**Evals** (short for *evaluations*) check the **agent's behaviour**. We write down example
conversations: what the customer says, which tools a good agent uses, and what a good
answer looks like. Then ADK runs the real agent on each one and gives it a **score**.

| | Tests (step 14) | Evals (this step) |
|---|---|---|
| Check | Our code | The agent's behaviour |
| Call Gemini | No | Yes, every case |
| Result | Pass or fail, always the same | Scores, which can change a little from run to run |
| Run | After every change (about a second) | Before a release, or after changing an instruction (about a minute) |

### What changed

```text
evals/
  shop.evalset.json   ← new: the example conversations (the "eval set")
  test_config.json    ← new: which scores to compute, and the pass marks
  test_evals.py       ← new: runs the eval set with pytest
requirements-dev.txt  ← changed: adds google-adk[eval], ADK's eval tools
```

Install ADK's eval tools (this takes a while: they are big):

```bash
pip install -r requirements-dev.txt
```

### Run the evals

```bash
pytest evals
```

```text
.                                                                        [100%]
1 passed in 52.74s
```

Plain `pytest` still runs only the fast tests in `tests/`. Evals call Gemini, so you run them on purpose.

To see every score, add `-s` (it prints big tables, so make your terminal wide):

```bash
pytest evals -s
```

```text
Summary: `EvalStatus.PASSED` for Metric: `tool_trajectory_avg_score`. Expected threshold: `1.0`, actual value: `1.0`.
Summary: `EvalStatus.PASSED` for Metric: `response_match_score`. Expected threshold: `0.3`, actual value: `0.79`.
```

### The eval set: `evals/shop.evalset.json`

It has six **eval cases**. Each one is a short conversation:

| Eval case | Customer says | A good agent uses |
|---|---|---|
| `greeting` | *Hi!* | no tools |
| `order_status` | *Where is my order ORD-1001?* | `get_order_status` |
| `unknown_order` | *Where is my order ORD-9999?* | `get_order_status` |
| `product_price` | *How much is the smartwatch?* | `get_product_info` |
| `that_item_follow_up` | *Where is my order ORD-1003?* then *Is that item waterproof?* | `get_order_status`, then `get_product_info` |
| `off_topic` | *What is the capital of France?* | no tools |

One case looks like this:

```json
{
  "eval_id": "order_status",
  "conversation": [
    {
      "user_content": {"role": "user", "parts": [{"text": "Where is my order ORD-1001?"}]},
      "final_response": {"role": "model", "parts": [{"text": "Your order ORD-1001 for the wireless earbuds has shipped and will arrive on Friday."}]},
      "intermediate_data": {"tool_uses": [{"name": "get_order_status", "args": {"order_id": "ORD-1001"}}]}
    }
  ],
  "session_input": {"app_name": "shop_agent", "user_id": "eval_user", "state": {"customer_name": "Alice"}}
}
```

| Field | Means |
|---|---|
| `user_content` | What the customer types |
| `final_response` | A **good answer** (the reference). The agent's words don't have to match exactly. |
| `intermediate_data.tool_uses` | The tools a good agent calls |
| `session_input.state` | The starting state, like `chat.py` sets it (step 09) |

`that_item_follow_up` has **two** turns in its `conversation`: it checks that state from step 10 really works.

### The scores: `evals/test_config.json`

```json
{
  "criteria": {
    "tool_trajectory_avg_score": {"threshold": 1.0, "match_type": "IN_ORDER", "ignore_args": true},
    "response_match_score": 0.3
  }
}
```

**1. `tool_trajectory_avg_score`: did it use the right tools?** The *trajectory* is the list of
tools the agent called. `1.0` means every case must use the expected tools.

- `IN_ORDER`: our tools must appear in this order, but **extra** calls are allowed.
  We need that, because the agents also call `transfer_to_agent` to pass the question around.
- `ignore_args`: compare only tool **names**. The model sometimes sends `"Smartwatch"` and
  sometimes `"smartwatch"`. Our tool accepts both, so both are fine.

**2. `response_match_score`: is the answer close to the good answer?** It counts how many
**words** the agent's answer shares with ours (a method called *ROUGE-1*), from 0 to 1.
It's a rough check: *"The smartwatch is $249, Alice!"* is a perfect answer, but scored only 0.47,
because it uses different words. That's why the pass mark is low (`0.3`).

The tool check is the strict one. The answer check catches answers that are completely off.

**3. Each case runs twice.** The model doesn't answer the same way every time, so ADK
runs each case **2 times** and averages the scores.

### The pytest file: `evals/test_evals.py`

```python
from google.adk.evaluation.agent_evaluator import AgentEvaluator
from shop_agent.agent import app

def test_shop_support_evals():
    asyncio.run(AgentEvaluator.evaluate(agent_module=app, eval_dataset_file_path_or_dir=str(EVAL_SET)))
```

`AgentEvaluator` runs every case against our real `app`, finds `test_config.json` in the same
folder, and fails the test if any score is below its pass mark.

> **What about `adk eval`?** ADK also has a command, `adk eval shop_agent evals/shop.evalset.json`.
> It loads `shop_agent` from its file path, so imports like `from shop_agent.config import MODEL`
> fail. Running the evals through pytest avoids that, and works the same on every computer.

### When an eval fails

A failing eval is **information**, not always a bug. Look at the big table (`pytest evals -s`):

- `expected_tool_calls` vs `actual_tool_calls`: which tool was missing?
- `expected_response` vs `actual_response`: was the answer wrong, or just worded differently?

Then decide: fix the agent (an instruction or a docstring), or fix the eval case
(the reference answer was too strict).

### Try it

1. Run `pytest evals -s`. Find the `that_item_follow_up` case in the tables and look at `actual_tool_calls`.
   Can you see the two `transfer_to_agent` calls between the specialists?
2. **Break the agent on purpose.** In `shop_agent/sub_agents/product_agent.py`, delete the line
   `Use the get_product_info tool to look up a product. Never invent details.`
   Run `pytest evals`. Does it still pass? Run `pytest` too: the fast tests don't notice. Undo the change.

### Exercise

1. **Add an eval case.** Copy `product_price` and make a new case `phone_case_stock` for
   *"Is the phone case in stock?"*. What should the reference answer be?
2. **Check the arguments too.** Set `"ignore_args": false` and run the evals a few times.
   Which case fails sometimes, and why? Set it back.
3. **Let a model be the judge.** Replace `response_match_score` with an LLM judge, which
   asks Gemini whether the answer *means* the same as the reference:
   ```json
   "final_response_match_v2": {"threshold": 0.8}
   ```
   Is it fairer to *"The smartwatch is $249, Alice!"*? (It also makes more Gemini calls.)

### What you learned

- **Tests** check your code; **evals** check how the agent **behaves**.
- An **eval set** is a list of example conversations: user messages, expected tools and good answers.
- `tool_trajectory_avg_score` checks the tools; `IN_ORDER` allows extra calls like `transfer_to_agent`.
- `response_match_score` compares words; it's rough, so its pass mark is low.
- Evals call the model, so run them on purpose: before a release or after changing an instruction.

---

## You made it 🎉

You built a customer support agent the way real teams do:

| Part | What you built |
|---|---|
| Part 1 | An agent, tools, and a team of agents, tried in `adk web` |
| Part 2 | A Runner, sessions, state, saved conversations, a service, an HTTP API, tests and evals |

### Where to go next

- **`output_key`**: save an agent's whole answer into the state automatically.
- **State prefixes**: `user:` and `app:` keys that are shared across sessions.
- **Guardrails**: callbacks that check messages before they reach the model.
- **Deploy**: run the API on Google Cloud Run.

The ADK docs: https://adk.dev
