Visual Studio Code 1.150

Show release notes after an update

Follow us on LinkedIn, X, Bluesky, Instagram | View online

Release date: December 9, 2026

Release highlights
This week, working across folders and repositories no longer requires separate sessions. Keep working from your phone or browser, and give agents the runtime context they need to help diagnose bugs.

Multi-root workspaces: Work across multiple local folders and Git repositories in one Agents window session (Experimental).

Remote sessions (Experimental): Use your own model routers and model API keys across remote agent hosts.

Continue on web or mobile: Check progress or answer an agent's questions in your browser, or scan a QR code to pick up the session in GitHub Mobile (Experimental).

Debug session context: Attach a debug session or paused debugger items to chat so an agent can help diagnose a bug without you copying runtime details.

Sandbox profiles: Reuse sandbox settings across remote agent hosts while applying different rules where needed.

SHA-256 Git repositories: Work with repositories that use SHA-256 commit hashes in Source Control and agent workflows.


Join us live on December 15 for GitHub Copilot Day and see how to use Copilot wherever you work. Watch developers take real coding tasks from idea to merge, see how Copilot Fusion picks the right models for each task, and learn how automations can handle repeat work.

Happy coding!

Already installed this update? Use Check for Updates in VS Code. For upcoming features, use the Insiders build.

In this update
Release highlights
Agents
Agent sessions
Agent sandboxing
Editor experience
Source control
Debugging
Extension authoring
Deprecated features and settings
Thank you
Agents
Multi-root workspace support (Experimental)
Setting: sessions.workspaces.enabled

Tasks often span more than one folder or repository. You can work across multiple local folders and Git repositories in a single Agents window session, either by adding folders on the fly to a session or by saving reusable workspaces.

Multi-folder sessions. Add local folders before sending a prompt or during a running chat with Add Context > Folder, and remove added folders anytime except the default folder. This works without enabling any setting.
Reusable workspaces. Create named .code-workspace workspaces with custom icons, colors, and a default folder from New > New Workspace, and group sessions by workspace in the Sessions list.
Per-repository changes and worktrees. Filter, commit, and discard changes per Git repository in the Changes tab, or select New Worktree for All Folders to create a separate worktree for each Git repository in the session up front.
Editor handoff. Move local multi-root workspaces between editor windows and the Agents window with Open in Agents and Open in Editor.

Multi-root workspace sessions apply to local sessions on your computer, not remote hosts, Dev Containers, or Cloud sessions. Custom instructions such as AGENTS.md and .github/copilot-instructions.md load only from the default folder in the workspace.

Learn more about working across multiple folders and workspaces in the Agents window.

Resume agent sessions after VS Code restarts
Setting:   chat.agentHost.resumeSessionsAfterRestart

You no longer have to wait for your agents to finish before you update VS Code. When VS Code restarts, for example because of an update, local Copilot harness sessions that were still active will continue automatically once VS Code is back.

Sessions that are waiting for your input, such as a tool confirmation or a question, don't continue on their own, so VS Code still warns you about them before it restarts.

To also continue sessions after you quit VS Code, set   chat.agentHost.resumeSessionsAfterRestart to afterShutdown, or set it to off to turn off this behavior.

Use your own model keys on remote agent hosts (Experimental)
Setting:   chat.agentHost.byokModels.directEndpoints.enabled

Previously, models you add with your own API key (BYOK) weren't available in remote agent host sessions. For local sessions, every request went through VS Code before it reached your provider.

With   chat.agentHost.byokModels.directEndpoints.enabled , VS Code shares your BYOK provider groups with your local and remote agent hosts. The agent host then calls each provider's endpoint directly with the group's API key. Azure providers that use your Microsoft account instead of an API key also work.

Your BYOK models appear in the model picker for sessions on remote agent hosts, such as hosts you connect to over SSH, a dev tunnel, or WSL. Agent hosts keep your keys in memory only. A remote host only receives models with public HTTPS endpoints that it can reach, so a model on your machine or local network, such as Ollama on localhost, is only available in local sessions.

This feature is still experimental. Give it a try, and let us know about any problems by filing an issue.

Model routers on remote agent hosts (Experimental)
Setting:   chat.copilot.modelRouter.enabled

Previously, a session on a remote agent host only offered the model routers that are stored on the remote machine and not the ones on your computer.

VS Code now shares the routers on your computer with the remote agent hosts it connects to directly, such as hosts you connect to over SSH, a dev tunnel, or WSL. Your routers appear on the Routers tab of the model picker in sessions on those hosts. From there, you can select New Router, or open a router's details and select Edit Router, to create or change a router without leaving the remote session.

Routing happens on the remote host, so a route can only use the models that are available there. Anyone that connects to that host can read the router configuration you share on it. A computer shared as a GitHub environment doesn't receive your routers and offers the routers stored on that computer instead.

Agent sessions
Continue sessions on the web or on your phone (Experimental)
Setting:   chat.agentHost.openOnWebAndMobile.enabled

Keep a code-change session moving when you step away from your development machine by checking the agent's progress or answering its questions. Scan a QR code to continue the session in GitHub Mobile, or open it in the Agents window in your browser.

To continue a session, select Continue on > Web or Mobile from its context menu or More Actions menu. You can also select Continue on Web or Continue on Mobile under the last response.

This works for cloud sessions, sessions on computers shared as GitHub environments, and local sessions. If needed, VS Code offers to share your computer as a GitHub environment. Sessions on computers shared through dev tunnels can continue on the web only.

Screenshot showing the Continue on Mobile dialog with a QR code that opens the session in GitHub Mobile and links to download the app for iOS or Android.

Identify sessions that need follow-up (Preview)
Setting: sessions.list.needsYou.enabled

Agents sometimes end a turn with a plain-text question, such as "Should I also update the tests?", instead of using a question prompt. This can make a session look finished and go unnoticed even though it still needs your response.

With the setting enabled, a Copilot decision model checks the last message of finished sessions and flags those that need your response. The session shows the same icon as a session waiting for input in every sessions-list grouping, whether or not Inbox mode is enabled. In Inbox mode, flagged sessions also appear above other finished sessions.

Screenshot showing a session flagged with the needs-input icon in the sessions list because the agent ended its turn by asking in plain text whether to use a light or dark theme.

The hover and screen reader label of the session explain why it is flagged. This feature sends session titles and the last agent message to the decision model with your Copilot account. Administrators can control it with the ChatSessionsDecisionModels policy.

Inbox priorities (Preview)
Settings: sessions.list.inboxPriorities.enabled, sessions.list.inboxPrioritiesHint.enabled

Inbox mode groups your Agents Window sessions by what needs your attention. However, priorities differ from person to person, so Inbox can use a Copilot decision model to raise sessions that match your own priorities.

With sessions.list.inboxPriorities.enabled, you can describe your priorities in ~/.copilot/inbox.md: each heading is a priority, and the text below it describes the priority. Sessions that match a priority appear first in their Inbox section, whether they are in inbox, working, on hold, or acknowledged.

Run Edit Inbox Priorities from the Inbox ... menu or the Command Palette to create the file with commented examples and open it.

Screenshot showing inbox.md with an Improve the inbox priority heading and a description to polish the experience and consider more features.

When sessions.list.inboxPrioritiesHint.enabled is on and you haven't written any priorities yet, inbox shows a hint with keyboard-accessible actions to edit your priorities or dismiss the hint.

Screenshot showing the Tell Inbox what matters to you hint with an Edit Priorities button and a dismiss action.

The hover and screen reader label of a session name the matched priority. Matching a priority doesn't change a session's Inbox category. This feature sends session titles, the last agent message, and your priorities to the decision model with your Copilot account. Administrators can control it with the ChatSessionsDecisionModels policy.

Mark inbox sessions as high priority (Experimental)
Setting: sessions.list.inboxHighPriority.enabled

Keep an important session more noticeable as it moves between Inbox, Working, and Acknowledged, without pinning it or changing its status. Select Mark as High Priority from the context menu of one or more sessions. Flagged sessions appear first in their current section, and the usual sort order still applies within each priority tier.

Select the flag on a row, or press Enter or Space on it, to clear the priority of that session without opening it. Screen readers announce the high-priority state. This feature is available by default in Inbox mode, and you can turn it off with sessions.list.inboxHighPriority.enabled.


Inbox category tabs (Experimental)
Setting: sessions.list.inboxTabs.enabled

If you prefer switching between inbox categories over expanding and collapsing them, enable sessions.list.inboxTabs.enabled to show Inbox, Working, On Hold, and Acknowledged as tabs above the sessions list. When the sidebar is too narrow for the labels, the tabs show the category icons instead. Use the kbst(Left) and kbst(Right) arrow keys to switch categories, and kbst(Tab) to move into the list. Pinned sessions, drafts, and archived sessions keep their own sections.


Agent sandboxing
Repair missing sandbox dependencies on Linux agent hosts
When agent sandboxing is enabled on a Linux agent host (such as a remote Linux host, WSL, or local Linux machine), it requires system dependencies like Bubblewrap (bwrap) and slirp4netns. Previously, if any of these dependencies were missing, you had to leave chat to install or configure them.

Now, the sandbox warning banner in chat includes a repair action. Selecting Repair checks what is missing on that host and walks you through fixing it:

Shows the missing packages and exact commands before running anything.
Runs the installation in a terminal on the session's host, where you can enter your sudo password if prompted.
Asks for a separate confirmation before changing any system security settings, such as unprivileged user namespaces.
Re-checks the sandbox when installation finishes and offers to restart the agent host so the changes take effect.

Learn more about installing sandbox dependencies.

Sandbox profiles for remote environments
Sandbox profiles let you save reusable sets of agent sandbox settings and assign different rules to each remote agent host. Sandbox profiles are now enabled by default.

You can create and manage sandbox profiles with Sandbox: Manage Sandbox Profiles and assign different rules to each remote agent host in Manage Remote Environments in the Agents window.

Changes you make to a profile will sync to your remote hosts, and if a conflict occurs between your local copy and the host's copy, you can explicitly update the host with your local version by using the Sync button in Manage Remote Environments.

Editor experience
Cards in the multi diff editor
Setting:   multiDiffEditor.experimental.variant

Review multi-file changes by file in the multi diff editor, which displays each file in its own card, for example when you view all changes of a commit. To go back to the previous layout, set   multiDiffEditor.experimental.variant to noCards.

After	Before
Screenshot of the multi diff editor showing the changes of three files, each in its own card with a border and rounded corners.	Screenshot of the previous multi diff editor showing the changes of the same three files without cards, separated only by their file headers.
Actions for new untitled files
Setting:   workbench.editor.experimental.emptyEditorHintActions

The redesigned empty editor experience for new untitled files is now enabled by default. Instead of showing inline links on the first line, a list of actions is shown. This lets you start typing immediately without accidental clicks. There are several actions available, such as generating code, selecting a language, reopening the file in another editor such as the Markdown editor, or starting a new chat editor.

You can start typing or select dismiss to hide the hint for the current editor, or select Don't Show Again to turn off empty editor hints altogether.

Screenshot of a new empty untitled editor showing the tab bar, line 1 clear at the top with the cursor, and the centered action list below with Generate Code, Select a Language, Open in Markdown Editor, New Chat Editor, and the footer with clickable dismiss and Don't Show Again links.

Modern file icons in color
You can now add color to the Modern file icons while keeping the same file and folder associations. Run Preferences: File Icon Theme and select VS Code Modern Color Icons.

Screenshot showing the same Explorer tree side by side, with colorful Modern file icons on the left and monochrome Modern file icons on the right.

Find icons by meaning
Icon pickers now search aliases, tags, categories, and descriptions, so you can find an icon without knowing its exact name. For example, search for test in a terminal's Change Icon picker to find testing-related icons.

Screenshot showing the terminal Change Icon picker with test in the search field and testing-related icons in the results.

Sharper GPU rendering on Windows (Experimental)
Setting:   editor.experimentalGpuAcceleration

The experimental GPU renderer that we introduced in the last release now renders text like the DOM editor on Windows:

ClearType: text uses LCD (subpixel) antialiasing, like the rest of VS Code, instead of grayscale antialiasing that looked blurry (#351651).
No more drifting text: at display scales and zoom levels such as 125% or 175%, letters no longer drift away from the cursor and the selection or overlap each other (#351715).
Crisper edges: text baselines, selections, and other backgrounds line up with whole device pixels, so they look sharp at fractional display scales and when you zoom out.
Zoomed-in comparison of the same code drawn by the GPU renderer on Windows: before, with grayscale antialiasing, and after, with ClearType antialiasing, which adds colored fringes to the edges of the letters.

Closer comparison of a gray comment drawn by the GPU renderer on Windows: before, every pixel of the letters is a shade of gray, and after, with ClearType, the edges of the letters have colored fringes.

The GPU renderer also works in notebook cells now, with line numbers and cell backgrounds (#351726).

ClearType requires WebGPU. When VS Code falls back to WebGL2, text stays grayscale.

To try it, set   editor.experimentalGpuAcceleration to on. Let us know how it works for you by filing an issue.

Source control
Support for SHA-256 repositories
VS Code now supports Git repositories that use SHA-256 object IDs (64-character commit hashes), which are available in public preview on GitHub. You can work with SHA-256 repositories across the built-in Git integration and agent workflows just as you do with SHA-1 repositories.

Debugging
Add debug session context to chat
Diagnose and fix bugs with an agent by attaching a running debug session or paused debugger items to a prompt in the Chat view.

In an editor window's Chat view, select Add Context (+) > Debug Session to attach a running or paused session, or right-click a session in Call Stack or an item in Variables or Watch and select Add to Chat.

A full session attachment captures a point-in-time snapshot of the session state, call stack, breakpoints, watch expressions, loaded variables, and recent Debug Console output, including in remote workspaces and with remote Agent Hosts.


Attaching a debug session doesn't give the agent live debugger control, and the snapshot stays attached even if the session ends before you send. Learn more about adding debug session context to chat or follow the guide for debugging and fixing a bug with an agent.

Extension authoring
Finalized workspace.isAgentManaged
The workspace.isAgentManaged API is now finalized, letting extensions determine if the current workspace is managed by an agent. Currently, this means that the workspace is in the Agents Window.

Deprecated features and settings
New deprecations in this release
None

Upcoming deprecations
The Local harness is deprecated and will be removed in February 2027.
Thank you
Contributions to vscode:

@gdomingu (Gabe D): Update copilotUpgrade path for GitHub settings PR #346089
@Orrison (Kevin Ullyott): Inbox mode: use a date and time picker for custom Snooze PR #352032
@Project516 (project516): fix: use XDG_RUNTIME_DIR for long portable IPC socket paths PR #351688
Contributions to node-pty:

@AdzerKI (Konstantin Adzer): fix: walk /proc/self/fd when close_range is not available PR #1012
Issue tracking
Contributions to our issue tracking:

@gjsjohnmurray (John Murray)
@RedCMD (RedCMD)
@IllusionMH (Andrii Dieiev)
@albertosantini (Alberto Santini)
We really appreciate people trying our new features as soon as they are ready, so check back here often and learn what's new.

If you'd like to read release notes for previous VS Code versions, go to Updates on code.visualstudio.com.

