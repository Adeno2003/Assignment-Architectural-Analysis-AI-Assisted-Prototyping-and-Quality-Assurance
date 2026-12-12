# NGINX Routing Lab

When two servers can answer the same request, which one gets the next turn? This dashboard follows a request through a common NGINX setup. Enter a number to see the split between two example Python backends and the destination of the last six requests.

[Open the live dashboard](https://adeno2003.github.io/Assignment-Architectural-Analysis-AI-Assisted-Prototyping-and-Quality-Assurance/)

## Architecture

NGINX Open Source is the application studied. A reverse proxy gives the client a single address. In this example NGINX chooses one server from its upstream group and sends the response back to the client. Both upstreams have equal weight. With default round-robin routing, they take turns. The Python backends belong to this example deployment. An upstream can run another language.

```mermaid
flowchart TD
    C["Browser"] -->|"HTTP request"| N["NGINX reverse proxy"]
    N -->|"One turn"| A["Python backend A"]
    N -->|"Next turn"| B["Python backend B"]
    A -->|"Response"| N
    B -->|"Response"| N
    N -->|"HTTP response"| C
```

The official example declares servers inside an `upstream` block and forwards requests to that group with `proxy_pass`. It confirms round-robin is the default. NGINX also supports different weights and a least-connected method. For two equally weighted, healthy servers, request counts are easy to predict. Even counts tell us little about response time if one request is much slower than another. [Official NGINX load-balancing guide](https://nginx.org/en/docs/http/load_balancing.html)

## What the prototype does

The browser handles the simulation with JavaScript. Sending 10 from zero gives each backend five requests. One more goes to A and the next goes to B. Invalid input keeps the current results. Reset clears the counters and turn history. Reloading the page starts a new session.

This project builds on [the earlier NGINX dashboard](https://github.com/Adeno2003/nginx-architecture-dashboard/tree/0f1a7998c1f8e5dbb30bdd00825b9edc3c34a210). That version showed totals and percentages. This version adds numbered destinations for the last six requests, including across batches. Typing a count and pressing Enter now runs the simulation. The diagram traces the response back through NGINX. A live deployment of this static page serves the simulator. The backend counts are calculated inside the tab. Measuring actual traffic, failures or response times would require an NGINX process and real upstreams.

## Run it

Open `index.html` in a browser, or start a local server from the repository folder:

```sh
python -m http.server 8000
```

Visit **http://localhost:8000**. On Windows, `py -m http.server 8000` also works. The app needs no account, API key, database or package install.

| File | What to look for |
| --- | --- |
| `index.html` | The diagram, input, buttons, counters and browser checklist |
| `logic.js` | Accepts whole numbers 1–100, distributes turns and builds the last six destinations |
| `script.js` | Connects the buttons and the Enter key to the counters and status message |
| `style.css` | Makes the two main panels sit side by side on larger screens and stack on phones |
| `tests/logic.test.js` | Eight checks for the routing rules and their boundaries |
| `qa/browser.py` | Repeats the user actions in Chromium and Firefox at four sizes |

## Reproduce the checks

Run `npm test` with Node.js 18 or newer. For the browser checks, install Python 3.10+ and run:

```sh
python -m pip install playwright==1.62.0
python -m playwright install chromium firefox
python qa/browser.py
```

The browser test starts its own local web server. To exercise a hosted copy, supply its full URL as the final argument. On Linux, the browser installer also supports `--with-deps` if system libraries are missing.

## QA results

| Check | Observed result |
| --- | --- |
| Logic tests | 8 passed, 0 failed. Cases cover the valid endpoints, invalid input, continuing turns, percentages, and the last six destinations. |
| Three batches | 10 produced A=5/B=5. Sending 1 gave A=6/B=5 and history ended at #11 A. Another 1 gave A=6/B=6 and #12 B. |
| Invalid and repeated input | Blank, 0, -1, 1.5, 101, letters and scientific notation each showed a warning and kept the total at 12. Double-clicking Send with 100 added exactly 200. |
| Reset | Both counts and both percentages returned to zero. The history showed “No requests yet.” |
| Keyboard and access | Tab reached the labeled input, Send and Reset in order. The Send button had a visible focus outline. Enter submitted the form. The status region displayed the validation warning. |
| Screen sizes | Chromium 151 and Firefox 153 passed at 1920×1080, 768×1024, 375×812 and 320×640. At both phone sizes the panels stacked without horizontal overflow. |
| Browser errors and loading | Both engines finished the local checks with zero console errors, uncaught page errors, failed requests or HTTP errors. Page loads ranged from 20–28 ms in Chromium and 44–243 ms in Firefox on the test machine. These local measurements vary by device and network. |

The published page also passed the desktop interaction checks in both browsers. The deployed HTML, CSS and two JavaScript files matched the tested source.

[GitHub Pages deployment](https://github.com/Adeno2003/Assignment-Architectural-Analysis-AI-Assisted-Prototyping-and-Quality-Assurance/actions/runs/48915030226)
