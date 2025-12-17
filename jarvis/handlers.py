"""
Command handlers for JARVIS: routing and processing user commands.
"""

from .classes.philosophy import PhilosophyCorner
from .classes.shortcuts import check_first_run, expand_alias, handle_shortcut, is_simple_mode, log_usage
from .logger import get_logger

# Initialize logger
logger = get_logger(__name__)


def handle_philosophy_command(msg, pc):
    """
    Handle philosophy-related commands.

    Commands:
        - 'quote' or 'stoic quote': Get random Stoic quote
        - 'prompt' or 'ritual': Get daily reflection prompt
        - 'log <text>': Save a personal reflection
        - 'reflect <text>': Save a personal reflection

    Args:
        msg (str): User message
        pc: PhilosophyCorner instance

    Returns:
        str or None: Response if philosophy command, None otherwise
    """
    msg_lower = msg.lower()

    # Check for philosophy keywords
    if any(keyword in msg_lower for keyword in ["quote", "stoic", "prompt", "ritual", "reflect", "philosophy"]):
        # Get Stoic quote
        if "quote" in msg_lower or "stoic" in msg_lower:
            quote = pc.get_quote()
            return f'📜 {quote["author"]}: "{quote["quote"]}"'

        # Get daily ritual prompt
        elif "prompt" in msg_lower or "ritual" in msg_lower:
            # Extract ritual type if specified
            ritual_type = None
            if "morning" in msg_lower:
                ritual_type = "morning_reflection"
            elif "evening" in msg_lower:
                ritual_type = "evening_review"
            elif "negative" in msg_lower or "visualization" in msg_lower:
                ritual_type = "negative_visualization"
            elif "discomfort" in msg_lower:
                ritual_type = "voluntary_discomfort"
            elif "memento" in msg_lower or "mortality" in msg_lower:
                ritual_type = "memento_mori"

            prompt = pc.get_daily_prompt(ritual_type)
            ritual_name = ritual_type.replace("_", " ").title() if ritual_type else "Daily Reflection"
            return f"🧘 {ritual_name}:\n{prompt}"

        # Log reflection
        elif "reflect" in msg_lower or ("log" in msg_lower and "reflection" not in msg_lower):
            # Extract reflection text after keyword
            if "reflect" in msg_lower:
                reflection = msg.split("reflect", 1)[-1].strip()
            else:
                reflection = msg.split("log", 1)[-1].strip()

            if reflection:
                return pc.log_reflection(reflection)
            else:
                return "Please provide your reflection after 'log' or 'reflect'."

        # General philosophy request
        elif "philosophy" in msg_lower:
            return "🏛️ Philosophy Corner Commands:\n- 'quote' - Get Stoic wisdom\n- 'prompt' - Daily reflection question\n- 'log <text>' - Save a reflection\n- 'ritual morning/evening' - Specific ritual prompts"

    return None  # Not a philosophy command


def handle_command(command, aura, pc, sc, quiz, accounting, offline_mode=False, **kwargs):
    """
    Main command router with AURA enhancement and secure notifications.

    Integrates all JARVIS features: philosophy, quizzes, notifications,
    and context-aware refinements. Handles offline mode gracefully.

    Args:
        command (str): User's input command
        aura: AURA instance
        pc: PhilosophyCorner instance
        sc: SecureChannel instance (or None if offline)
        quiz: CodingQuiz instance
        accounting: AccountingModule instance
        offline_mode (bool): Whether offline mode is enabled
        **kwargs: All new module instances

    Returns:
        str or None: Enhanced response if command recognized, None to pass to Grok API
    """
    # Extract new modules from kwargs
    tasks = kwargs.get("tasks")
    notes = kwargs.get("notes")
    passwords = kwargs.get("passwords")
    clipboard = kwargs.get("clipboard")
    timer = kwargs.get("timer")
    weather = kwargs.get("weather")
    habits = kwargs.get("habits")
    filesearch = kwargs.get("filesearch")
    websearch = kwargs.get("websearch")
    summarizer = kwargs.get("summarizer")
    memory_search = kwargs.get("memory_search")
    briefing = kwargs.get("briefing")

    # Extract v2.0 modules from kwargs
    vpn = kwargs.get("vpn")
    feed = kwargs.get("feed")
    profile = kwargs.get("profile")
    music = kwargs.get("music")
    feedback_module = kwargs.get("feedback")
    analytics = kwargs.get("analytics")
    monetize = kwargs.get("monetize")
    share = kwargs.get("share")
    email = kwargs.get("email")
    github = kwargs.get("github")
    # Check first run and show welcome
    first_run_msg = check_first_run()
    if first_run_msg:
        return first_run_msg

    # Expand aliases and log usage
    command = expand_alias(command)
    log_usage(command)
    lower_cmd = command.lower()
    base_response = ""
    task_type = "general"

    logger.debug(f"Processing command: {lower_cmd[:50]}...")

    # Handle shortcuts first (help, walkthrough, pool, sim)
    shortcut_response = handle_shortcut(command)
    if shortcut_response:
        return shortcut_response

    # Simple mode guard - block all advanced commands (comprehensive list)
    if is_simple_mode():
        advanced_keywords = [
            "github",
            "password",
            "pass ",
            "backup",
            "briefing",
            "iot",
            "vision",
            "proactive",
            "dashboard",
            "monitor",
            "vpn",
            "email",
            "mail",
            "share",
            "analytics",
            "shell",
            "monetize",
            "webhook",
            "invoice",
            "summarize",
            "convert",
            "clip",
            "ui ",
            "feed",
            "music",
            "profile",
            "aura",
            "feedback",
            "habit",
            "file",
            "find ",
            "remember",
            "search",
            "quiz",
            "lights",
            "temperature",
            "scene",
            "screenshot",
            "analyze",
            "voice",
            "unified",
            "prioritize",
            "saas",
            "research",
            "vector",
            "websearch",
            "multitask",
            "smart home",
            "alerts",
            "system status",
            "timer",
            "pomodoro",
        ]
        if any(kw in lower_cmd for kw in advanced_keywords):
            return "Advanced feature. Set AETHERIUS_SIMPLE_MODE=false to unlock."

    # Quiz command (with score logging and Stoic support)
    if "quiz" in lower_cmd or "code terms" in lower_cmd:
        logger.info("Quiz command executed")
        base_response = quiz.run_quiz()
        task_type = "code"
        # Log score to reflections
        pc.log_reflection(f"Coding Quiz Score: {quiz.score}/5")
        # Trigger Stoic quote if low score
        if quiz.score < 3:
            stoic_quote = pc.get_quote(theme="anxiety")
            base_response += f"\n\n💭 {stoic_quote['quote']} — {stoic_quote['author']}"

    # Philosophy commands
    elif any(
        keyword in lower_cmd for keyword in ["quote", "stoic", "prompt", "ritual", "reflect", "philosophy", "log"]
    ):
        philosophy_response = handle_philosophy_command(command, pc)
        if philosophy_response:
            base_response = philosophy_response
            task_type = "philosophy"

    # Help command - handled by shortcuts module now
    elif lower_cmd in ["commands"]:
        from jarvis.classes.shortcuts import get_quick_help

        base_response = get_quick_help()
        task_type = "help"

    # === DAILY BRIEFING ===
    elif lower_cmd in ["briefing", "morning", "good morning"] or "briefing" in lower_cmd:
        if briefing:
            base_response = briefing.quick_briefing() if "quick" in lower_cmd else briefing.generate_morning_briefing()
            task_type = "productivity"

    # === TASK MANAGEMENT ===
    elif lower_cmd.startswith("todo ") or lower_cmd.startswith("task ") or lower_cmd in ["todo", "tasks"]:
        if tasks:
            if "add" in lower_cmd:
                desc = command.split("add", 1)[-1].strip()
                priority = "high" if "!" in desc else "medium"
                base_response = tasks.add_task(desc.replace("!", "").strip(), priority)
            elif "done" in lower_cmd or "complete" in lower_cmd:
                try:
                    task_id = int("".join(filter(str.isdigit, command)))
                    base_response = tasks.complete_task(task_id)
                except (ValueError, AttributeError):
                    base_response = "Usage: todo done <id>"
            elif "delete" in lower_cmd:
                try:
                    task_id = int("".join(filter(str.isdigit, command)))
                    base_response = tasks.delete_task(task_id)
                except (ValueError, AttributeError):
                    base_response = "Usage: todo delete <id>"
            else:
                base_response = tasks.list_tasks()
            task_type = "productivity"

    # === NOTES ===
    elif lower_cmd.startswith("note ") or lower_cmd == "notes":
        if notes:
            if "search" in lower_cmd:
                keyword = command.split("search", 1)[-1].strip()
                base_response = notes.search_notes(keyword)
            elif "list" in lower_cmd or lower_cmd == "notes":
                base_response = notes.list_notes()
            else:
                content = command.split("note", 1)[-1].strip()
                base_response = notes.add_note(content)
            task_type = "notes"

    # === TIMER/POMODORO ===
    elif "timer" in lower_cmd or "pomodoro" in lower_cmd:
        if timer:
            if "pomodoro" in lower_cmd:
                base_response = timer.pomodoro()
            elif "break" in lower_cmd:
                base_response = timer.long_break() if "long" in lower_cmd else timer.short_break()
            elif "status" in lower_cmd:
                base_response = timer.timer_status()
            else:
                try:
                    minutes = int("".join(filter(str.isdigit, command)))
                    base_response = timer.start_timer(minutes)
                except ValueError:
                    base_response = "Usage: timer <minutes> OR pomodoro"
            task_type = "productivity"

    # === WEATHER ===
    elif "weather" in lower_cmd:
        if weather:
            base_response = weather.get_forecast() if "forecast" in lower_cmd else weather.get_weather()
            task_type = "information"

    # === HABITS ===
    elif "habit" in lower_cmd:
        if habits:
            if "add" in lower_cmd:
                name = command.split("add", 1)[-1].strip()
                base_response = habits.add_habit(name)
            elif "check" in lower_cmd or "done" in lower_cmd:
                name = command.split("check" if "check" in lower_cmd else "done", 1)[-1].strip()
                base_response = habits.check_habit(name)
            elif "review" in lower_cmd:
                base_response = habits.weekly_review()
            else:
                base_response = habits.list_habits()
            task_type = "productivity"

    # === FILE SEARCH ===
    elif "find" in lower_cmd or "locate" in lower_cmd:
        if filesearch:
            keyword = command.split("find" if "find" in lower_cmd else "locate", 1)[-1].strip()
            base_response = filesearch.search_by_name(keyword) if keyword else "Usage: find <filename>"
            task_type = "search"

    # === WEB SEARCH ===
    elif lower_cmd.startswith("search "):
        if websearch:
            query = command.split("search", 1)[-1].strip()
            base_response = websearch.search(query)
            task_type = "search"

    # === PASSWORD MANAGER ===
    elif lower_cmd.startswith("pass "):
        if passwords:
            if "setup" in lower_cmd:
                pwd = command.split("setup", 1)[-1].strip()
                base_response = passwords.setup_master_password(pwd)
            elif "unlock" in lower_cmd:
                pwd = command.split("unlock", 1)[-1].strip()
                base_response = passwords.unlock(pwd)
            elif "lock" in lower_cmd:
                base_response = passwords.lock()
            elif "list" in lower_cmd:
                base_response = passwords.list_services()
            task_type = "security"

    # === CLIPBOARD ===
    elif "clip" in lower_cmd:
        if clipboard:
            base_response = (
                clipboard.list_history()
                if "history" in lower_cmd or "list" in lower_cmd
                else clipboard.clear_history()
                if "clear" in lower_cmd
                else "Usage: clip history | clip clear"
            )
            task_type = "utility"

    # === MEMORY SEARCH ===
    elif "remember" in lower_cmd:
        if memory_search:
            keyword = command.split("remember", 1)[-1].strip()
            base_response = memory_search.search_conversations(keyword)
            task_type = "search"

    # === SUMMARIZE ===
    elif "summarize" in lower_cmd:
        if summarizer:
            if "url" in lower_cmd or "http" in command:
                url = command.split()[-1]
                base_response = summarizer.summarize_url(url)
            else:
                filepath = command.split("summarize", 1)[-1].strip()
                base_response = summarizer.summarize_file(filepath)
            task_type = "ai"

    # === EMAIL ===
    elif "email" in lower_cmd or "mail" in lower_cmd:
        if email:
            base_response = (
                email.check_mail()
                if "check" in lower_cmd
                else email.summarize_inbox()
                if "summar" in lower_cmd
                else email.get_setup_instructions()
            )
            task_type = "communication"

    # === GITHUB ===
    elif "github" in lower_cmd or lower_cmd == "gh":
        if github:
            base_response = (
                github.get_pull_requests()
                if "pr" in lower_cmd
                else github.get_issues()
                if "issue" in lower_cmd
                else github.get_status()
            )
            task_type = "development"

    # === NEW MARVEL-STYLE FEATURES ===

    # === PROACTIVE MONITORING ===
    elif "proactive" in lower_cmd:
        proactive = kwargs.get("proactive")
        if proactive:
            if "on" in lower_cmd or "start" in lower_cmd:
                base_response = proactive.start_monitoring()
            elif "off" in lower_cmd or "stop" in lower_cmd:
                base_response = proactive.stop_monitoring()
            elif "suggest" in lower_cmd:
                base_response = proactive.check_for_suggestions()
            elif "time" in lower_cmd:
                time_str = command.split("time", 1)[-1].strip()
                base_response = proactive.set_morning_time(time_str)
            else:
                base_response = "Usage: proactive on/off | proactive suggest | proactive time 08:00"
            task_type = "system"

    # === DASHBOARD ===
    elif "dashboard" in lower_cmd:
        dashboard = kwargs.get("dashboard")
        if dashboard:
            if "on" in lower_cmd or "start" in lower_cmd:
                base_response = dashboard.start()
            elif "off" in lower_cmd or "stop" in lower_cmd:
                base_response = dashboard.stop()
            task_type = "system"

    # === IOT / SMART HOME ===
    elif "lights" in lower_cmd or "temperature" in lower_cmd or "scene" in lower_cmd:
        iot = kwargs.get("iot")
        if iot:
            if "lights" in lower_cmd:
                action = "on" if "on" in lower_cmd else "off"
                base_response = iot.lights_control(action)
            elif "temp" in lower_cmd:
                try:
                    degrees = int("".join(filter(str.isdigit, command)))
                    base_response = iot.temperature_control(degrees)
                except ValueError:
                    base_response = "Usage: temperature <degrees>"
            elif "scene" in lower_cmd:
                scene = command.split("scene", 1)[-1].strip()
                base_response = iot.execute_scene(scene)
            task_type = "iot"

    # === VISION/SCREENSHOTS ===
    elif "screenshot" in lower_cmd or "analyze" in lower_cmd and "image" in lower_cmd:
        vision = kwargs.get("vision")
        if vision:
            if "screenshot" in lower_cmd:
                if "list" in lower_cmd:
                    base_response = vision.list_screenshots()
                else:
                    base_response = vision.take_screenshot()
            elif "analyze" in lower_cmd:
                filepath = command.split("analyze", 1)[-1].strip()
                base_response = vision.analyze_image(filepath)
            task_type = "vision"

    # === SYSTEM MONITORING ===
    elif "monitor" in lower_cmd or "system" in lower_cmd and "status" in lower_cmd:
        monitor = kwargs.get("monitor")
        if monitor:
            if "monitor on" in lower_cmd or "monitor start" in lower_cmd:
                base_response = monitor.start_monitoring()
            elif "monitor off" in lower_cmd or "monitor stop" in lower_cmd:
                base_response = monitor.stop_monitoring()
            elif "system status" in lower_cmd or "monitor status" in lower_cmd:
                base_response = monitor.get_status()
            elif "alerts" in lower_cmd:
                base_response = monitor.get_recent_alerts()
            task_type = "system"

    # === MULTI-TASKING UI ===
    elif "ui" in lower_cmd or "multitask" in lower_cmd or "holographic" in lower_cmd:
        multitask_ui = kwargs.get("multitask_ui")
        if multitask_ui:
            if "start" in lower_cmd or "on" in lower_cmd or "launch" in lower_cmd:
                base_response = multitask_ui.start()
            elif "stop" in lower_cmd or "off" in lower_cmd or "close" in lower_cmd:
                base_response = multitask_ui.stop()
            elif "status" in lower_cmd:
                base_response = multitask_ui.get_status()
            else:
                base_response = "Usage: ui start | ui stop | ui status\nLaunches Marvel-style split-pane dashboard"
            task_type = "system"

    # === VPN COMMANDS (v2.0) ===
    elif "vpn" in lower_cmd and vpn:
        if "connect" in lower_cmd:
            parts = command.split()
            server = parts[-1] if len(parts) > 2 else "US-East"
            base_response = vpn.connect(server)
            if analytics:
                analytics.log_event("vpn_connect", {"server": server})
        elif "disconnect" in lower_cmd:
            base_response = vpn.disconnect()
            if analytics:
                analytics.log_event("vpn_disconnect")
        elif "status" in lower_cmd:
            base_response = vpn.status()
        else:
            base_response = (
                "VPN Commands:\n- vpn connect [server] (e.g., vpn connect US-East)\n- vpn disconnect\n- vpn status"
            )
        task_type = "vpn"

    # === UNIFIED FEED (v2.0) ===
    elif "feed" in lower_cmd and feed:
        if "recent" in lower_cmd or "show" in lower_cmd:
            items = feed.get_recent_feed(10)
            base_response = f"📰 Recent Feed ({len(items)} items):\n" + "\n".join(
                [f"- [{i['category']}] {i['title']}" for i in items[:5]]
            )
        elif "filter" in lower_cmd:
            category = command.split("filter")[-1].strip()
            items = feed.filter_feed(category=category)
            base_response = f"📰 {category.title()} Feed ({len(items)} items)"
        else:
            base_response = "Feed Commands:\n- feed recent\n- feed filter <category>"
        task_type = "feed"

    # === PROFILE (v2.0) ===
    elif "profile" in lower_cmd and profile:
        if "update" in lower_cmd:
            parts = command.split("update")[-1].strip().split()
            if len(parts) >= 2:
                field = parts[0]
                value = " ".join(parts[1:])
                base_response = profile.update_field(field, value)
                if analytics:
                    analytics.log_event("profile_update", {"field": field})
            else:
                base_response = "Usage: profile update <field> <value>"
        elif "show" in lower_cmd or lower_cmd == "profile":
            prof = profile.get_profile()
            base_response = "👤 Profile:\n" + "\n".join([f"- {k}: {v}" for k, v in prof.items()])
        else:
            base_response = "Profile Commands:\n- profile show\n- profile update <field> <value>"
        task_type = "profile"

    # === MUSIC MODULE (v2.0) ===
    elif "music" in lower_cmd and music:
        if "generate" in lower_cmd or "riff" in lower_cmd:
            mood = "calm"
            for m in ["calm", "energetic", "focus", "creative", "relaxed"]:
                if m in lower_cmd:
                    mood = m
                    break
            riff = music.generate_riff(mood)
            base_response = f"🎵 Generated {mood} riff:\n{riff}"
            if analytics:
                analytics.log_event("music_generate", {"mood": mood})
        elif "recommend" in lower_cmd:
            base_response = music.get_mood_recommendation()
        else:
            base_response = (
                "Music Commands:\n- music generate [mood] (calm/energetic/focus/creative/relaxed)\n- music recommend"
            )
        task_type = "music"

    # === FEEDBACK (v2.0) ===
    elif "feedback" in lower_cmd and feedback_module:
        if "submit" in lower_cmd or "add" in lower_cmd:
            text = command.split("feedback")[-1].split("submit")[-1].split("add")[-1].strip()
            if text:
                base_response = feedback_module.add_feedback("suggestion", text, 0)
                if analytics:
                    analytics.log_event("feedback_submit", {"category": "suggestion"})
            else:
                base_response = "Usage: feedback submit <your feedback>"
        elif "analyze" in lower_cmd:
            base_response = feedback_module.analyze()
        elif "recent" in lower_cmd:
            recent = feedback_module.get_recent_feedback(5)
            base_response = f"💬 Recent Feedback ({len(recent)} items)"
        else:
            base_response = "Feedback Commands:\n- feedback submit <text>\n- feedback analyze\n- feedback recent"
        task_type = "feedback"

    # === ANALYTICS (v2.0) ===
    elif "analytics" in lower_cmd and analytics:
        if "stats" in lower_cmd:
            base_response = analytics.get_usage_stats()
        elif "insights" in lower_cmd:
            base_response = analytics.get_insights()
        else:
            base_response = "Analytics Commands:\n- analytics stats\n- analytics insights"
        task_type = "analytics"

    # === MONETIZATION (v2.0) ===
    elif monetize and ("premium" in lower_cmd or "upgrade" in lower_cmd):
        if "upgrade" in lower_cmd:
            base_response = monetize.upgrade_to_premium()
            if analytics:
                analytics.log_event("premium_upgrade")
        elif "usage" in lower_cmd or "stats" in lower_cmd:
            base_response = monetize.get_usage_stats()
        else:
            base_response = "Premium Commands:\n- premium upgrade\n- premium usage"
        task_type = "monetization"

    # === QUICK SHARE (v2.0) ===
    elif "share" in lower_cmd and share:
        if "export" in lower_cmd:
            base_response = "Share Export: Use web UI for full export functionality"
        elif "generate" in lower_cmd:
            base_response = "Share Generate: Use web UI to generate share codes"
        else:
            base_response = (
                "Share Commands: Available in web UI\n- Export notes/tasks to Markdown\n- Generate shareable codes"
            )
        task_type = "share"

    # === AUTO-BACKUP & SYNC (v2.0) ===
    elif "backup" in lower_cmd or "sync" in lower_cmd:
        backup_module = kwargs.get("backup")
        if backup_module:
            if "sync" in lower_cmd and "now" in lower_cmd:
                base_response = backup_module.sync_all_to_cloud()
                if analytics:
                    analytics.log_event("backup_sync")
            elif "sync" in lower_cmd:
                base_response = backup_module.sync_all_to_cloud()
                if analytics:
                    analytics.log_event("backup_sync")
            elif "restore" in lower_cmd:
                parts = command.split()
                if len(parts) >= 2:
                    backup_name = parts[-1]
                    base_response = backup_module.restore_from_backup(backup_name)
                else:
                    base_response = "Usage: backup restore <backup_name>\nSee 'backup list' for available backups"
            elif "list" in lower_cmd:
                base_response = backup_module.list_backups()
            elif "local" in lower_cmd or "create" in lower_cmd:
                base_response = backup_module.create_local_backup()
                if analytics:
                    analytics.log_event("backup_local")
            else:
                base_response = "Backup Commands:\n- backup local (create local backup)\n- backup sync (sync to cloud)\n- backup list (view available backups)\n- backup restore <name> (restore from backup)"
            task_type = "backup"
        else:
            base_response = "Backup module not initialized"
            task_type = "error"

    # === PRIORITIZATION FRAMEWORK ===
    elif "dev" in lower_cmd or "roadmap" in lower_cmd:
        prioritize = kwargs.get("prioritize")
        if prioritize:
            if "add" in lower_cmd:
                parts = command.split("add")[-1].strip().split()
                if len(parts) >= 2:
                    category = parts[-1].lower()
                    feature = " ".join(parts[:-1])
                    base_response = prioritize.add_feature(feature, category)
                    if analytics:
                        analytics.log_event("dev_add_feature", {"category": category})
                else:
                    base_response = "Usage: dev add <feature> <must|should|could|wont>"
            elif "roadmap" in lower_cmd or "show" in lower_cmd:
                base_response = prioritize.get_roadmap()
            elif "move" in lower_cmd:
                parts = command.split()
                if len(parts) >= 5:  # dev move feature from X to Y
                    feature = " ".join(parts[2:-3])
                    from_cat = parts[-3]
                    to_cat = parts[-1]
                    base_response = prioritize.move_feature(feature, from_cat, to_cat)
                else:
                    base_response = "Usage: dev move <feature> from <category> to <category>"
            else:
                base_response = "Dev Commands:\n- dev add <feature> <must|should|could|wont>\n- dev roadmap\n- dev move <feature> from <cat> to <cat>"
            task_type = "development"
        else:
            base_response = "Prioritization module not initialized"
            task_type = "error"

    # === GAMIFICATION & CHALLENGES ===
    elif "challenge" in lower_cmd:
        if habits:
            if "daily" in lower_cmd or "today" in lower_cmd:
                base_response = habits.get_daily_challenge()
            elif "achievements" in lower_cmd:
                base_response = habits.get_achievements()
            else:
                base_response = habits.get_daily_challenge()
            task_type = "challenge"
        else:
            base_response = "Habit tracker not initialized"
            task_type = "error"

    elif "achievements" in lower_cmd:
        if habits:
            base_response = habits.get_achievements()
            task_type = "gamification"
        else:
            base_response = "Habit tracker not initialized"
            task_type = "error"

    # === A/B TESTING ===
    elif "test" in lower_cmd and monetize:
        if "assign" in lower_cmd:
            parts = command.split()
            test_id = parts[-1] if len(parts) >= 2 else "test_1"
            variant = monetize.assign_variant(test_id)
            base_response = f"🧪 Assigned to variant {variant} for test: {test_id}"
            if analytics:
                analytics.log_event("ab_test_assign", {"test_id": test_id, "variant": variant})
        elif "analyze" in lower_cmd:
            parts = command.split()
            test_id = parts[-1] if len(parts) >= 2 else "test_1"
            base_response = monetize.analyze_test(test_id)
        elif "list" in lower_cmd:
            base_response = monetize.list_tests()
        else:
            base_response = "Test Commands:\n- test assign <id>\n- test analyze <id>\n- test list"
        task_type = "ab_testing"

    # === AI INSIGHTS ===
    elif "insights" in lower_cmd and "generate" in lower_cmd:
        if analytics:
            base_response = analytics.generate_ai_insights()
            if analytics:
                analytics.log_event("ai_insights_generated")
            task_type = "ai_insights"
        else:
            base_response = "Analytics not initialized"
            task_type = "error"

    # === MONETIZATION DASHBOARD ===
    elif "monetize" in lower_cmd and "dashboard" in lower_cmd:
        if monetize:
            base_response = monetize.get_dashboard_text()
            task_type = "monetization"
        else:
            base_response = "Monetization module not initialized"
            task_type = "error"

    # === CURIOSITY ENGINE ===
    elif "curiosity" in lower_cmd:
        curiosity = kwargs.get("curiosity")
        if curiosity:
            if "whatif" in lower_cmd or "what if" in lower_cmd:
                base_response = curiosity.generate_what_if()
                if analytics:
                    analytics.log_event("curiosity_whatif")
            elif "experiment" in lower_cmd:
                base_response = curiosity.thought_experiment()
                if analytics:
                    analytics.log_event("curiosity_experiment")
            elif "mashup" in lower_cmd or "creative" in lower_cmd:
                base_response = curiosity.creative_mashup()
                if analytics:
                    analytics.log_event("curiosity_mashup")
            elif "daily" in lower_cmd or "today" in lower_cmd:
                base_response = curiosity.get_daily_curiosity()
            else:
                base_response = curiosity.random_spark()
                if analytics:
                    analytics.log_event("curiosity_spark")
            task_type = "curiosity"
        else:
            base_response = "Curiosity Engine not initialized"
            task_type = "error"

    # === SAMPLES & ONBOARDING ===
    elif "sample" in lower_cmd:
        samples = kwargs.get("samples")
        if samples:
            if "tour" in lower_cmd or "onboarding" in lower_cmd:
                tour = samples.get_onboarding_tour()
                lines = ["🎯 Onboarding Tour - 6 Steps to Get Started:\n"]
                for step in tour:
                    lines.append(f"Step {step['step']}: {step['title']}")
                    lines.append(f"  Command: {step['command']}")
                    lines.append(f"  {step['description']}\n")
                base_response = "\n".join(lines)
            elif "random" in lower_cmd:
                parts = command.split()
                category = parts[2] if len(parts) > 2 else None
                sample = samples.get_random(category)
                base_response = f"💡 Try this: {sample}"
            else:
                categories = samples.get_all_categories()
                base_response = f"📋 Sample categories: {', '.join(categories)}\nTry: sample random <category>"
            task_type = "samples"
        else:
            base_response = "Samples not initialized"
            task_type = "error"

    # === CONFIGURATION MANAGEMENT ===
    elif "config" in lower_cmd:
        config_mgr = kwargs.get("config")
        if config_mgr:
            if "set" in lower_cmd or "update" in lower_cmd:
                parts = command.split(maxsplit=2)
                if len(parts) >= 3:
                    key = parts[1]
                    value = parts[2]
                    try:
                        # Try to parse as JSON for complex values
                        import json

                        value = json.loads(value)
                    except:
                        pass
                    base_response = config_mgr.set(key, value)
                else:
                    base_response = "Usage: config update <key> <value>"
            elif "get" in lower_cmd:
                parts = command.split(maxsplit=1)
                if len(parts) >= 2:
                    key = parts[1]
                    value = config_mgr.get(key)
                    base_response = f"⚙️ {key} = {value}"
                else:
                    base_response = "Usage: config get <key>"
            elif "export" in lower_cmd or "show" in lower_cmd:
                base_response = config_mgr.export_config()
            else:
                base_response = "⚙️ Config commands: config show | config get <key> | config update <key> <value>"
            task_type = "config"
        else:
            base_response = "Config not initialized"
            task_type = "error"

    # === PRIVACY CONTROLS ===
    elif "privacy" in lower_cmd:
        privacy = kwargs.get("privacy")
        if privacy:
            if "toggle" in lower_cmd or "switch" in lower_cmd:
                parts = command.split()
                if len(parts) >= 2:
                    feature = parts[1] if parts[1] != "toggle" else (parts[2] if len(parts) > 2 else None)
                    if feature:
                        result = privacy.toggle(feature)
                        base_response = result["message"]
                    else:
                        base_response = "Usage: privacy toggle <feature>\nFeatures: offline_mode, data_wipe_protection"
                else:
                    base_response = "Usage: privacy toggle <feature>\nFeatures: offline_mode, data_wipe_protection"
            elif "offline" in lower_cmd:
                if "on" in lower_cmd or "enable" in lower_cmd:
                    result = privacy.enable_offline_mode()
                    base_response = result["message"]
                elif "off" in lower_cmd or "disable" in lower_cmd:
                    result = privacy.disable_offline_mode()
                    base_response = result["message"]
                else:
                    status = "ON" if privacy.is_offline() else "OFF"
                    base_response = f"✈️ Offline mode is currently {status}\nUsage: privacy offline on/off"
            elif "wipe" in lower_cmd or "delete" in lower_cmd:
                if "confirm" in lower_cmd or "yes" in lower_cmd:
                    result = privacy.data_wipe(confirmation=True)
                    base_response = result["message"]
                    if result.get("errors"):
                        base_response += f"\nErrors: {', '.join(result['errors'])}"
                else:
                    base_response = "⚠️ DATA WIPE WARNING\nThis will permanently delete ALL encrypted data files!\nTo proceed: privacy wipe confirm"
            elif "status" in lower_cmd or "show" in lower_cmd:
                status = privacy.get_status()
                lines = ["🔒 Privacy Settings:"]
                for key, value in status["settings"].items():
                    lines.append(f"  {key}: {'ON' if value else 'OFF'}")
                base_response = "\n".join(lines)
            else:
                base_response = "🔒 Privacy commands:\n- privacy offline on/off\n- privacy toggle <feature>\n- privacy wipe confirm\n- privacy status"
            task_type = "privacy"
        else:
            base_response = "Privacy controls not initialized"
            task_type = "error"

    # Accounting commands
    elif "invoice" in lower_cmd:
        # Parse: invoice 100 USD or invoice 50 EUR
        parts = command.split()
        if len(parts) >= 2:
            try:
                amount = float(parts[1])
                currency = parts[2].upper() if len(parts) > 2 else "USD"
                base_response = accounting.generate_invoice(amount, currency, secure_channel=sc)
                task_type = "accounting"
            except ValueError:
                base_response = "Usage: invoice <amount> [currency]\nExample: invoice 100 USD"
                task_type = "help"
        else:
            base_response = "Usage: invoice <amount> [currency]\nExample: invoice 100 USD"
            task_type = "help"

    elif "convert" in lower_cmd and "to" in lower_cmd:
        # Parse: convert 100 USD to EUR
        try:
            parts = command.split()
            amount_idx = parts.index("convert") + 1
            to_idx = parts.index("to")

            amount = float(parts[amount_idx])
            from_currency = parts[amount_idx + 1].upper() if len(parts) > amount_idx + 1 else "USD"
            to_currency = parts[to_idx + 1].upper() if len(parts) > to_idx + 1 else "USD"

            converted = accounting.convert_currency(amount, from_currency, to_currency)
            base_response = f"💱 {amount} {from_currency} = {converted} {to_currency}"
            task_type = "accounting"
        except (ValueError, IndexError):
            base_response = "Usage: convert <amount> <from> to <to>\nExample: convert 100 USD to EUR"
            task_type = "help"

    elif "currencies" in lower_cmd or "rates" in lower_cmd:
        base_response = accounting.list_currencies()
        task_type = "accounting"

    # Detect other task types from command content
    elif "code" in lower_cmd or "programming" in lower_cmd:
        task_type = "code"
    elif "music" in lower_cmd:
        task_type = "music"

    # Apply AURA enhancement to all responses
    if base_response:
        aura.add_context(command)
        enhanced_response = aura.suggest_refinement(base_response, task_type)

        # Secure notification handling
        if "notify" in lower_cmd:
            if not offline_mode and sc:
                subject = "JARVIS Quiz Update" if "quiz" in lower_cmd else "JARVIS Notification"
                notify_response = sc.send_email_notification(subject, enhanced_response)
                enhanced_response += f"\n{notify_response}"
            else:
                enhanced_response += "\n📝 Offline: Notification logged locally instead."

        return enhanced_response

    # Command not recognized - will be sent to Grok API (with AURA context tracking)
    aura.add_context(command)
    return None
