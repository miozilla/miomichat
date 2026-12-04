# miomichat 💬⏏️
miomichat : | Miomichat | Lightweight CLI AI Chatbot Demo, Vibe Coding, Antigravity |


## Objectives
- To Demonstrate Vibe Coding Lightweight CLI AI Chatbot Project (version 1)
- **Final Objective**: To Build one chatbot application (Miomichat), one unified user interface, multiple AI model providers, and the ability to switch between AI providers without changing the chatbot application.


## How Run Demo
Run the executable directly from Command Prompt:

```cmd
dist\miomichat.exe
```

## Notes
**Guardrails** : Because demo AI Api is a shared public resource without authentication:
- **POC Safeguard**: A local cooldown timer of **45 seconds** is enforced between successful user requests.
- If a user sends another prompt before 45 seconds have passed, Miomichat blocks the request and calculates the remaining wait time:
  ```
  Miomichat: Please wait 32 seconds before sending your next message.
  ```
- **API `Retry-After` Header**: If the upstream service returns HTTP `429 Too Many Requests` with a `Retry-After` header, Miomichat respects that header and sets the cooldown accordingly.
- **Failed Requests**: Network timeouts and connection drops do not activate or extend the cooldown.
- *Note: This cooldown is an application safeguard for this Proof of Concept; upstream limits may vary based on server capacity.*

---

## Similar Skill Sets
- Claude Code, Cursor / Grok Build


## Miomichat
![miomichat001.png](./media/miomichat001.png)

![miomichat016.png](./media/miomichat016.png)

## Demo Architecture Diagram
![miomichat002.png](./media/miomichat002.png)

![miomichat003.png](./media/miomichat003.png)

## Demo Expected Output Design
![miomichat004.png](./media/miomichat004.png)


## Miomichat – Model-Agnostic Multi-Provider AI Chatbot Architecture (Final Product)
![miomichat014.png](./media/miomichat014.png)

![miomichat015.png](./media/miomichat015.png)


## Miomichat Vibe Coding Implementation Demo
![miomichat005.png](./media/miomichat005.png)

![miomichat006.png](./media/miomichat006.png)

![miomichat007.png](./media/miomichat007.png)

![miomichat008.png](./media/miomichat008.png)

![miomichat009.png](./media/miomichat009.png)

![miomichat010.png](./media/miomichat010.png)

![miomichat011.png](./media/miomichat011.png)

![miomichat012.png](./media/miomichat012.png)

![miomichat013.png](./media/miomichat013.png)

## Related Projects
![vibecodeagycli 🐍⚙️📳](https://github.com/miozilla/vibecodeagycli)
