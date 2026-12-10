# Individual Contribution Report – Alexandra ENE

Throughout the Generative AI project, I worked on several weekly exercises, focusing on developing AI agents, testing their behavior, and improving their reliability. I also contributed to integrating and testing the different components of the application.

**Weeks 1–2:** I started by setting up the project environment and working with local AI models using Ollama. I experimented with model responses and tested their consistency. In Week 2, I worked on extracting structured information from user messages using zero-shot and few-shot prompting. I also tested how different prompts affected the accuracy of the extracted information.

**Week 4:** I worked on implementing an AI agent capable of using tools to complete tasks. This included handling tool calls, managing the agent's execution loop, and adding limits to prevent infinite loops. I also worked on testing the agent's behavior and recording execution traces.

**Week 6:** I worked on implementing persistent memory and connecting external tools using MCP. This involved storing and retrieving information, managing memory records, and understanding how agents can communicate with external services.

**Week 8:** I worked on implementing retry mechanisms and human-in-the-loop approval using LangGraph. I tested how the system handled failed operations and how a human could approve or reject an action before the workflow continued. I also worked on debugging the approval system and making sure the decisions were handled correctly.

**Weeks 10–12:** I worked on testing and integrating the evaluation, guardrail, and security components into the application showcase. This involved running the different test suites, examining execution traces, and checking how the system handled errors, unsafe inputs, and security-related situations. The tests for these three weeks passed successfully, with 23 tests in total.

**Final Integration and Testing:** I contributed to improving the integrated application by fixing dependencies, debugging the AI agent's review process, and connecting retrieved evidence to the reviewer. I also worked on creating an interactive showcase where the different components could be demonstrated, including invoice processing, human approval, architecture, execution traces, and automated tests.

Overall, this project helped me better understand how AI agents work, especially how they use tools, store information, handle failures, and make decisions safely. I also improved my Python, debugging, and testing skills and gained experience working with different AI frameworks and integrating components into one application.