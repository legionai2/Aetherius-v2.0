"""
Tests for remaining coverage gaps: handlers.py, vector_search.py, plugin_manager.py
Targeting 60%+ coverage on each module with behavioral tests.
"""

import pytest
import os
import json
from unittest.mock import Mock, patch, MagicMock
from collections import Counter


class TestHandlersPhilosophy:
    """Tests for handle_philosophy_command in handlers.py."""
    
    @pytest.fixture
    def philosophy_corner(self):
        """Mock PhilosophyCorner instance."""
        pc = Mock()
        pc.get_quote.return_value = {"author": "Marcus Aurelius", "quote": "Test wisdom"}
        pc.get_daily_prompt.return_value = "Reflect on today's challenges."
        pc.log_reflection.return_value = "Reflection saved."
        return pc
    
    def test_philosophy_quote_command(self, philosophy_corner):
        """Test getting a stoic quote."""
        from jarvis.handlers import handle_philosophy_command
        result = handle_philosophy_command("give me a quote", philosophy_corner)
        assert "Marcus Aurelius" in result
        assert "Test wisdom" in result
        philosophy_corner.get_quote.assert_called_once()
    
    def test_philosophy_stoic_keyword(self, philosophy_corner):
        """Test stoic keyword triggers quote."""
        from jarvis.handlers import handle_philosophy_command
        result = handle_philosophy_command("stoic wisdom please", philosophy_corner)
        assert "Marcus Aurelius" in result
    
    def test_philosophy_prompt_command(self, philosophy_corner):
        """Test getting a daily prompt."""
        from jarvis.handlers import handle_philosophy_command
        result = handle_philosophy_command("give me a prompt", philosophy_corner)
        assert "Reflect" in result
        philosophy_corner.get_daily_prompt.assert_called()
    
    def test_philosophy_morning_ritual(self, philosophy_corner):
        """Test morning ritual prompt."""
        from jarvis.handlers import handle_philosophy_command
        result = handle_philosophy_command("morning ritual prompt", philosophy_corner)
        philosophy_corner.get_daily_prompt.assert_called_with("morning_reflection")
    
    def test_philosophy_evening_ritual(self, philosophy_corner):
        """Test evening ritual prompt."""
        from jarvis.handlers import handle_philosophy_command
        result = handle_philosophy_command("evening ritual", philosophy_corner)
        philosophy_corner.get_daily_prompt.assert_called_with("evening_review")
    
    def test_philosophy_negative_visualization(self, philosophy_corner):
        """Test negative visualization ritual."""
        from jarvis.handlers import handle_philosophy_command
        result = handle_philosophy_command("negative visualization prompt", philosophy_corner)
        philosophy_corner.get_daily_prompt.assert_called_with("negative_visualization")
    
    def test_philosophy_discomfort_ritual(self, philosophy_corner):
        """Test voluntary discomfort ritual."""
        from jarvis.handlers import handle_philosophy_command
        result = handle_philosophy_command("discomfort ritual", philosophy_corner)
        philosophy_corner.get_daily_prompt.assert_called_with("voluntary_discomfort")
    
    def test_philosophy_memento_mori(self, philosophy_corner):
        """Test memento mori ritual."""
        from jarvis.handlers import handle_philosophy_command
        result = handle_philosophy_command("memento mori prompt", philosophy_corner)
        philosophy_corner.get_daily_prompt.assert_called_with("memento_mori")
    
    def test_philosophy_reflect_with_text(self, philosophy_corner):
        """Test logging a reflection."""
        from jarvis.handlers import handle_philosophy_command
        result = handle_philosophy_command("reflect Today was challenging", philosophy_corner)
        assert result == "Reflection saved."
        philosophy_corner.log_reflection.assert_called_with("Today was challenging")
    
    def test_philosophy_reflect_empty(self, philosophy_corner):
        """Test reflect with no text."""
        from jarvis.handlers import handle_philosophy_command
        result = handle_philosophy_command("reflect", philosophy_corner)
        assert "Please provide" in result
    
    def test_philosophy_log_command(self, philosophy_corner):
        """Test log command for reflections."""
        from jarvis.handlers import handle_philosophy_command
        result = handle_philosophy_command("philosophy log My thoughts today", philosophy_corner)
        assert result == "Reflection saved."
    
    def test_philosophy_general_help(self, philosophy_corner):
        """Test general philosophy command shows help."""
        from jarvis.handlers import handle_philosophy_command
        result = handle_philosophy_command("philosophy", philosophy_corner)
        assert "Philosophy Corner Commands" in result
    
    def test_philosophy_non_matching(self, philosophy_corner):
        """Test non-philosophy command returns None."""
        from jarvis.handlers import handle_philosophy_command
        result = handle_philosophy_command("check the weather", philosophy_corner)
        assert result is None


class TestHandlersMainRouter:
    """Tests for handle_command main router."""
    
    @pytest.fixture
    def mock_modules(self):
        """Create mock instances for all modules."""
        return {
            'aura': Mock(),
            'pc': Mock(get_quote=Mock(return_value={"quote": "Test", "author": "Test"})),
            'sc': Mock(),
            'quiz': Mock(run_quiz=Mock(return_value="Quiz started"), score=4),
            'accounting': Mock(),
            'tasks': Mock(list_tasks=Mock(return_value="No tasks"), 
                         add_task=Mock(return_value="Task added")),
            'notes': Mock(list_notes=Mock(return_value="No notes")),
            'timer': Mock(start_timer=Mock(return_value="Timer started")),
            'weather': Mock(get_weather=Mock(return_value="Sunny, 72F")),
            'habits': Mock(list_habits=Mock(return_value="No habits")),
            'websearch': Mock(search=Mock(return_value="Search results")),
            'briefing': Mock(generate_morning_briefing=Mock(return_value="Good morning!")),
        }
    
    @patch('jarvis.handlers.check_first_run', return_value=None)
    @patch('jarvis.handlers.expand_alias', side_effect=lambda x: x)
    @patch('jarvis.handlers.log_usage')
    @patch('jarvis.handlers.handle_shortcut', return_value=None)
    @patch('jarvis.handlers.is_simple_mode', return_value=False)
    def test_quiz_command(self, mock_simple, mock_shortcut, mock_log, mock_expand, mock_first, mock_modules):
        """Test quiz command routing."""
        from jarvis.handlers import handle_command
        mock_modules['quiz'].run_quiz.return_value = "Quiz started: Answer 5 questions"
        result = handle_command("quiz", mock_modules['aura'], mock_modules['pc'], 
                               mock_modules['sc'], mock_modules['quiz'], mock_modules['accounting'])
        mock_modules['quiz'].run_quiz.assert_called_once()
    
    @patch('jarvis.handlers.check_first_run', return_value=None)
    @patch('jarvis.handlers.expand_alias', side_effect=lambda x: x)
    @patch('jarvis.handlers.log_usage')
    @patch('jarvis.handlers.handle_shortcut', return_value=None)
    @patch('jarvis.handlers.is_simple_mode', return_value=False)
    def test_tasks_list(self, mock_simple, mock_shortcut, mock_log, mock_expand, mock_first, mock_modules):
        """Test tasks list command."""
        from jarvis.handlers import handle_command
        result = handle_command("tasks", mock_modules['aura'], mock_modules['pc'],
                               mock_modules['sc'], mock_modules['quiz'], mock_modules['accounting'],
                               tasks=mock_modules['tasks'])
        mock_modules['tasks'].list_tasks.assert_called()
    
    @patch('jarvis.handlers.check_first_run', return_value=None)
    @patch('jarvis.handlers.expand_alias', side_effect=lambda x: x)
    @patch('jarvis.handlers.log_usage')
    @patch('jarvis.handlers.handle_shortcut', return_value=None)
    @patch('jarvis.handlers.is_simple_mode', return_value=False)
    def test_todo_add(self, mock_simple, mock_shortcut, mock_log, mock_expand, mock_first, mock_modules):
        """Test todo add command."""
        from jarvis.handlers import handle_command
        result = handle_command("todo add Buy groceries", mock_modules['aura'], mock_modules['pc'],
                               mock_modules['sc'], mock_modules['quiz'], mock_modules['accounting'],
                               tasks=mock_modules['tasks'])
        mock_modules['tasks'].add_task.assert_called()
    
    @patch('jarvis.handlers.check_first_run', return_value=None)
    @patch('jarvis.handlers.expand_alias', side_effect=lambda x: x)
    @patch('jarvis.handlers.log_usage')
    @patch('jarvis.handlers.handle_shortcut', return_value=None)
    @patch('jarvis.handlers.is_simple_mode', return_value=True)
    def test_simple_mode_blocks_advanced(self, mock_simple, mock_shortcut, mock_log, mock_expand, mock_first, mock_modules):
        """Test simple mode blocks advanced commands."""
        from jarvis.handlers import handle_command
        result = handle_command("github status", mock_modules['aura'], mock_modules['pc'],
                               mock_modules['sc'], mock_modules['quiz'], mock_modules['accounting'])
        assert "Advanced feature" in result


class TestHandlersCommands:
    """Additional tests for handle_command covering more branches."""
    
    @pytest.fixture
    def mock_all_modules(self):
        """Create comprehensive mock modules."""
        return {
            'aura': Mock(),
            'pc': Mock(get_quote=Mock(return_value={"quote": "Test", "author": "Test"}),
                      log_reflection=Mock(return_value="Logged")),
            'sc': Mock(),
            'quiz': Mock(run_quiz=Mock(return_value="Quiz"), score=4),
            'accounting': Mock(),
            'tasks': Mock(list_tasks=Mock(return_value="Tasks"), 
                         add_task=Mock(return_value="Added"),
                         complete_task=Mock(return_value="Done"),
                         delete_task=Mock(return_value="Deleted")),
            'notes': Mock(list_notes=Mock(return_value="Notes"),
                         add_note=Mock(return_value="Note added"),
                         search_notes=Mock(return_value="Found")),
            'timer': Mock(start_timer=Mock(return_value="Timer started"),
                         pomodoro=Mock(return_value="Pomodoro"),
                         short_break=Mock(return_value="Short break"),
                         long_break=Mock(return_value="Long break"),
                         timer_status=Mock(return_value="Status")),
            'weather': Mock(get_weather=Mock(return_value="72F"),
                           get_forecast=Mock(return_value="Forecast")),
            'habits': Mock(list_habits=Mock(return_value="Habits"),
                          add_habit=Mock(return_value="Habit added"),
                          check_habit=Mock(return_value="Checked"),
                          weekly_review=Mock(return_value="Review")),
            'filesearch': Mock(search_by_name=Mock(return_value="Found file")),
            'websearch': Mock(search=Mock(return_value="Results")),
            'passwords': Mock(setup_master_password=Mock(return_value="Setup"),
                             unlock=Mock(return_value="Unlocked"),
                             lock=Mock(return_value="Locked"),
                             list_services=Mock(return_value="Services")),
            'clipboard': Mock(list_history=Mock(return_value="History"),
                             clear_history=Mock(return_value="Cleared")),
            'memory_search': Mock(search_conversations=Mock(return_value="Memory")),
            'summarizer': Mock(summarize_file=Mock(return_value="Summary"),
                              summarize_url=Mock(return_value="URL summary")),
            'briefing': Mock(generate_morning_briefing=Mock(return_value="Briefing"),
                            quick_briefing=Mock(return_value="Quick")),
            'proactive': Mock(start_monitoring=Mock(return_value="Started"),
                             stop_monitoring=Mock(return_value="Stopped"),
                             check_for_suggestions=Mock(return_value="Suggestions"),
                             set_morning_time=Mock(return_value="Time set")),
        }
    
    def _call_handler(self, cmd, modules):
        """Helper to call handle_command with mocks."""
        from jarvis.handlers import handle_command
        kwargs = {k: v for k, v in modules.items() 
                  if k not in ('aura', 'pc', 'sc', 'quiz', 'accounting')}
        with patch('jarvis.handlers.check_first_run', return_value=None), \
             patch('jarvis.handlers.expand_alias', side_effect=lambda x: x), \
             patch('jarvis.handlers.log_usage'), \
             patch('jarvis.handlers.handle_shortcut', return_value=None), \
             patch('jarvis.handlers.is_simple_mode', return_value=False):
            return handle_command(cmd, modules['aura'], modules['pc'], modules['sc'],
                                 modules['quiz'], modules['accounting'], **kwargs)
    
    def test_notes_list(self, mock_all_modules):
        """Test notes list command."""
        self._call_handler("notes", mock_all_modules)
        mock_all_modules['notes'].list_notes.assert_called()
    
    def test_notes_add(self, mock_all_modules):
        """Test note add command."""
        self._call_handler("note My new note", mock_all_modules)
        mock_all_modules['notes'].add_note.assert_called()
    
    def test_notes_search(self, mock_all_modules):
        """Test note search command."""
        self._call_handler("note search keyword", mock_all_modules)
        mock_all_modules['notes'].search_notes.assert_called()
    
    def test_timer_start(self, mock_all_modules):
        """Test timer start command."""
        self._call_handler("timer 25", mock_all_modules)
        mock_all_modules['timer'].start_timer.assert_called_with(25)
    
    def test_timer_pomodoro(self, mock_all_modules):
        """Test pomodoro command."""
        self._call_handler("pomodoro", mock_all_modules)
        mock_all_modules['timer'].pomodoro.assert_called()
    
    def test_timer_short_break(self, mock_all_modules):
        """Test short break command."""
        self._call_handler("timer break", mock_all_modules)
        mock_all_modules['timer'].short_break.assert_called()
    
    def test_timer_long_break(self, mock_all_modules):
        """Test long break command."""
        self._call_handler("timer long break", mock_all_modules)
        mock_all_modules['timer'].long_break.assert_called()
    
    def test_timer_status(self, mock_all_modules):
        """Test timer status command."""
        self._call_handler("timer status", mock_all_modules)
        mock_all_modules['timer'].timer_status.assert_called()
    
    def test_weather(self, mock_all_modules):
        """Test weather command."""
        self._call_handler("weather", mock_all_modules)
        mock_all_modules['weather'].get_weather.assert_called()
    
    def test_weather_forecast(self, mock_all_modules):
        """Test weather forecast command."""
        self._call_handler("weather forecast", mock_all_modules)
        mock_all_modules['weather'].get_forecast.assert_called()
    
    def test_habits_list(self, mock_all_modules):
        """Test habits list command."""
        self._call_handler("habit", mock_all_modules)
        mock_all_modules['habits'].list_habits.assert_called()
    
    def test_habits_add(self, mock_all_modules):
        """Test habit add command."""
        self._call_handler("habit add Exercise", mock_all_modules)
        mock_all_modules['habits'].add_habit.assert_called()
    
    def test_habits_check(self, mock_all_modules):
        """Test habit check command."""
        self._call_handler("habit check Exercise", mock_all_modules)
        mock_all_modules['habits'].check_habit.assert_called()
    
    def test_habits_review(self, mock_all_modules):
        """Test habit review command."""
        self._call_handler("habit review", mock_all_modules)
        mock_all_modules['habits'].weekly_review.assert_called()
    
    def test_find_file(self, mock_all_modules):
        """Test find file command."""
        self._call_handler("find test.py", mock_all_modules)
        mock_all_modules['filesearch'].search_by_name.assert_called()
    
    def test_web_search(self, mock_all_modules):
        """Test web search command."""
        self._call_handler("search python tutorials", mock_all_modules)
        mock_all_modules['websearch'].search.assert_called()
    
    def test_clipboard_history(self, mock_all_modules):
        """Test clipboard history command."""
        self._call_handler("clip history", mock_all_modules)
        mock_all_modules['clipboard'].list_history.assert_called()
    
    def test_clipboard_clear(self, mock_all_modules):
        """Test clipboard clear command."""
        self._call_handler("clip clear", mock_all_modules)
        mock_all_modules['clipboard'].clear_history.assert_called()
    
    def test_memory_search(self, mock_all_modules):
        """Test remember command."""
        self._call_handler("remember yesterday", mock_all_modules)
        mock_all_modules['memory_search'].search_conversations.assert_called()
    
    def test_summarize_file(self, mock_all_modules):
        """Test summarize file command."""
        self._call_handler("summarize document.txt", mock_all_modules)
        mock_all_modules['summarizer'].summarize_file.assert_called()
    
    def test_summarize_url(self, mock_all_modules):
        """Test summarize URL command."""
        self._call_handler("summarize url https://example.com", mock_all_modules)
        mock_all_modules['summarizer'].summarize_url.assert_called()
    
    def test_briefing(self, mock_all_modules):
        """Test briefing command."""
        self._call_handler("briefing", mock_all_modules)
        mock_all_modules['briefing'].generate_morning_briefing.assert_called()
    
    def test_quick_briefing(self, mock_all_modules):
        """Test quick briefing command."""
        self._call_handler("quick briefing", mock_all_modules)
        mock_all_modules['briefing'].quick_briefing.assert_called()
    
    def test_proactive_start(self, mock_all_modules):
        """Test proactive start command."""
        self._call_handler("proactive on", mock_all_modules)
        mock_all_modules['proactive'].start_monitoring.assert_called()
    
    def test_proactive_stop(self, mock_all_modules):
        """Test proactive stop command."""
        self._call_handler("proactive off", mock_all_modules)
        mock_all_modules['proactive'].stop_monitoring.assert_called()
    
    def test_proactive_suggest(self, mock_all_modules):
        """Test proactive suggest command."""
        self._call_handler("proactive suggest", mock_all_modules)
        mock_all_modules['proactive'].check_for_suggestions.assert_called()
    
    def test_proactive_time(self, mock_all_modules):
        """Test proactive time command."""
        self._call_handler("proactive time 08:00", mock_all_modules)
        mock_all_modules['proactive'].set_morning_time.assert_called()
    
    def test_todo_complete(self, mock_all_modules):
        """Test todo complete command."""
        self._call_handler("todo done 1", mock_all_modules)
        mock_all_modules['tasks'].complete_task.assert_called_with(1)
    
    def test_todo_delete(self, mock_all_modules):
        """Test todo delete command."""
        self._call_handler("todo delete 1", mock_all_modules)
        mock_all_modules['tasks'].delete_task.assert_called_with(1)


class TestHandlersV2Features:
    """Tests for v2.0 features in handlers.py."""
    
    @pytest.fixture
    def v2_modules(self):
        """Create v2.0 module mocks."""
        return {
            'aura': Mock(),
            'pc': Mock(),
            'sc': Mock(),
            'quiz': Mock(score=4),
            'accounting': Mock(),
            'vpn': Mock(connect=Mock(return_value="Connected"),
                       disconnect=Mock(return_value="Disconnected"),
                       status=Mock(return_value="Status")),
            'feed': Mock(get_recent_feed=Mock(return_value=[{"category": "news", "title": "Test"}]),
                        filter_feed=Mock(return_value=[])),
            'profile': Mock(get_profile=Mock(return_value={"name": "Test"}),
                           update_field=Mock(return_value="Updated")),
            'music': Mock(generate_riff=Mock(return_value="C-E-G"),
                         get_mood_recommendation=Mock(return_value="Recommendation")),
            'feedback': Mock(add_feedback=Mock(return_value="Added"),
                            analyze=Mock(return_value="Analysis"),
                            get_recent_feedback=Mock(return_value=[])),
            'analytics': Mock(get_usage_stats=Mock(return_value="Stats"),
                             get_insights=Mock(return_value="Insights"),
                             log_event=Mock()),
            'monetize': Mock(upgrade_to_premium=Mock(return_value="Upgraded"),
                            get_usage_stats=Mock(return_value="Usage")),
            'share': Mock(),
            'dashboard': Mock(start=Mock(return_value="Started"),
                             stop=Mock(return_value="Stopped")),
            'iot': Mock(lights_control=Mock(return_value="Lights"),
                       temperature_control=Mock(return_value="Temp"),
                       execute_scene=Mock(return_value="Scene")),
            'vision': Mock(take_screenshot=Mock(return_value="Screenshot"),
                          list_screenshots=Mock(return_value="List"),
                          analyze_image=Mock(return_value="Analysis")),
            'monitor': Mock(start_monitoring=Mock(return_value="Started"),
                           stop_monitoring=Mock(return_value="Stopped"),
                           get_status=Mock(return_value="Status"),
                           get_recent_alerts=Mock(return_value="Alerts")),
            'multitask_ui': Mock(start=Mock(return_value="Started"),
                                stop=Mock(return_value="Stopped"),
                                get_status=Mock(return_value="Status")),
            'backup': Mock(sync_all_to_cloud=Mock(return_value="Synced"),
                          create_local_backup=Mock(return_value="Created"),
                          list_backups=Mock(return_value="Backups"),
                          restore_from_backup=Mock(return_value="Restored")),
        }
    
    def _call_handler(self, cmd, modules):
        """Helper to call handle_command with mocks."""
        from jarvis.handlers import handle_command
        kwargs = {k: v for k, v in modules.items() 
                  if k not in ('aura', 'pc', 'sc', 'quiz', 'accounting')}
        with patch('jarvis.handlers.check_first_run', return_value=None), \
             patch('jarvis.handlers.expand_alias', side_effect=lambda x: x), \
             patch('jarvis.handlers.log_usage'), \
             patch('jarvis.handlers.handle_shortcut', return_value=None), \
             patch('jarvis.handlers.is_simple_mode', return_value=False):
            return handle_command(cmd, modules['aura'], modules['pc'], modules['sc'],
                                 modules['quiz'], modules['accounting'], **kwargs)
    
    def test_vpn_connect(self, v2_modules):
        """Test VPN connect command."""
        self._call_handler("vpn connect US-East", v2_modules)
        v2_modules['vpn'].connect.assert_called()
    
    def test_share_export(self, v2_modules):
        """Test share export command."""
        result = self._call_handler("share export", v2_modules)
        assert result is not None
    
    def test_vpn_status(self, v2_modules):
        """Test VPN status command."""
        self._call_handler("vpn status", v2_modules)
        v2_modules['vpn'].status.assert_called()
    
    def test_feed_recent(self, v2_modules):
        """Test feed recent command."""
        result = self._call_handler("feed recent", v2_modules)
        v2_modules['feed'].get_recent_feed.assert_called()
    
    def test_feed_filter(self, v2_modules):
        """Test feed filter command."""
        self._call_handler("feed filter news", v2_modules)
        v2_modules['feed'].filter_feed.assert_called()
    
    def test_profile_show(self, v2_modules):
        """Test profile show command."""
        result = self._call_handler("profile show", v2_modules)
        v2_modules['profile'].get_profile.assert_called()
    
    def test_profile_update(self, v2_modules):
        """Test profile update command."""
        self._call_handler("profile update name John", v2_modules)
        v2_modules['profile'].update_field.assert_called()
    
    def test_music_generate(self, v2_modules):
        """Test music generate command."""
        result = self._call_handler("music generate calm", v2_modules)
        v2_modules['music'].generate_riff.assert_called()
    
    def test_music_recommend(self, v2_modules):
        """Test music recommend command."""
        self._call_handler("music recommend", v2_modules)
        v2_modules['music'].get_mood_recommendation.assert_called()
    
    def test_premium_usage(self, v2_modules):
        """Test premium usage command."""
        self._call_handler("premium usage", v2_modules)
        v2_modules['monetize'].get_usage_stats.assert_called()
    
    def test_share_generate(self, v2_modules):
        """Test share generate command."""
        result = self._call_handler("share generate", v2_modules)
        assert result is not None
    
    def test_analytics_stats(self, v2_modules):
        """Test analytics stats command."""
        self._call_handler("analytics stats", v2_modules)
        v2_modules['analytics'].get_usage_stats.assert_called()
    
    def test_analytics_insights(self, v2_modules):
        """Test analytics insights command."""
        self._call_handler("analytics insights", v2_modules)
        v2_modules['analytics'].get_insights.assert_called()
    
    def test_premium_upgrade(self, v2_modules):
        """Test premium upgrade command."""
        self._call_handler("premium upgrade", v2_modules)
        v2_modules['monetize'].upgrade_to_premium.assert_called()
    
    def test_dashboard_start(self, v2_modules):
        """Test dashboard start command."""
        self._call_handler("dashboard on", v2_modules)
        v2_modules['dashboard'].start.assert_called()
    
    def test_dashboard_stop(self, v2_modules):
        """Test dashboard off command."""
        self._call_handler("dashboard off", v2_modules)
        v2_modules['dashboard'].stop.assert_called()
    
    def test_lights_on(self, v2_modules):
        """Test lights on command."""
        self._call_handler("lights on", v2_modules)
        v2_modules['iot'].lights_control.assert_called_with('on')
    
    def test_lights_off(self, v2_modules):
        """Test lights off command."""
        self._call_handler("lights off", v2_modules)
        v2_modules['iot'].lights_control.assert_called_with('off')
    
    def test_temperature(self, v2_modules):
        """Test temperature command."""
        self._call_handler("temperature 72", v2_modules)
        v2_modules['iot'].temperature_control.assert_called_with(72)
    
    def test_scene(self, v2_modules):
        """Test scene command."""
        self._call_handler("scene movie", v2_modules)
        v2_modules['iot'].execute_scene.assert_called()
    
    def test_screenshot(self, v2_modules):
        """Test screenshot command."""
        self._call_handler("screenshot", v2_modules)
        v2_modules['vision'].take_screenshot.assert_called()
    
    def test_screenshot_list(self, v2_modules):
        """Test screenshot list command."""
        self._call_handler("screenshot list", v2_modules)
        v2_modules['vision'].list_screenshots.assert_called()
    
    def test_monitor_start(self, v2_modules):
        """Test monitor start command."""
        self._call_handler("monitor on", v2_modules)
        v2_modules['monitor'].start_monitoring.assert_called()
    
    def test_monitor_stop(self, v2_modules):
        """Test monitor stop command."""
        self._call_handler("monitor off", v2_modules)
        v2_modules['monitor'].stop_monitoring.assert_called()
    
    def test_monitor_alerts(self, v2_modules):
        """Test monitor alerts command."""
        self._call_handler("monitor alerts", v2_modules)
        v2_modules['monitor'].get_recent_alerts.assert_called()
    
    def test_ui_start(self, v2_modules):
        """Test UI start command."""
        self._call_handler("ui start", v2_modules)
        v2_modules['multitask_ui'].start.assert_called()
    
    def test_ui_stop(self, v2_modules):
        """Test UI stop command."""
        self._call_handler("ui stop", v2_modules)
        v2_modules['multitask_ui'].stop.assert_called()
    
    def test_backup_sync(self, v2_modules):
        """Test backup sync command."""
        self._call_handler("backup sync now", v2_modules)
        v2_modules['backup'].sync_all_to_cloud.assert_called()
    
    def test_backup_local(self, v2_modules):
        """Test backup local command."""
        self._call_handler("backup local", v2_modules)
        v2_modules['backup'].create_local_backup.assert_called()
    
    def test_backup_list(self, v2_modules):
        """Test backup list command."""
        self._call_handler("backup list", v2_modules)
        v2_modules['backup'].list_backups.assert_called()


class TestHandlersExtraCommands:
    """Extra command tests for handlers.py 60%+ coverage."""
    
    @pytest.fixture
    def extra_modules(self):
        """Create extra module mocks."""
        return {
            'aura': Mock(),
            'pc': Mock(get_quote=Mock(return_value={"quote": "Test", "author": "Test"})),
            'sc': Mock(),
            'quiz': Mock(score=4),
            'accounting': Mock(),
            'email': Mock(check_mail=Mock(return_value="Mail"),
                         summarize_inbox=Mock(return_value="Summary"),
                         get_setup_instructions=Mock(return_value="Setup")),
            'github': Mock(get_pull_requests=Mock(return_value="PRs"),
                          get_issues=Mock(return_value="Issues"),
                          get_status=Mock(return_value="Status")),
            'passwords': Mock(setup_master_password=Mock(return_value="Setup"),
                             unlock=Mock(return_value="Unlocked"),
                             lock=Mock(return_value="Locked"),
                             list_services=Mock(return_value="Services")),
            'prioritize': Mock(add_feature=Mock(return_value="Added"),
                              get_roadmap=Mock(return_value="Roadmap")),
            'voice': Mock(enable=Mock(return_value="Enabled"),
                         disable=Mock(return_value="Disabled"),
                         set_wake_word=Mock(return_value="Set")),
        }
    
    def _call_handler(self, cmd, modules):
        """Helper to call handle_command with mocks."""
        from jarvis.handlers import handle_command
        kwargs = {k: v for k, v in modules.items() 
                  if k not in ('aura', 'pc', 'sc', 'quiz', 'accounting')}
        with patch('jarvis.handlers.check_first_run', return_value=None), \
             patch('jarvis.handlers.expand_alias', side_effect=lambda x: x), \
             patch('jarvis.handlers.log_usage'), \
             patch('jarvis.handlers.handle_shortcut', return_value=None), \
             patch('jarvis.handlers.is_simple_mode', return_value=False):
            return handle_command(cmd, modules['aura'], modules['pc'], modules['sc'],
                                 modules['quiz'], modules['accounting'], **kwargs)
    
    def test_email_check(self, extra_modules):
        """Test email check command."""
        self._call_handler("email check", extra_modules)
        extra_modules['email'].check_mail.assert_called()
    
    def test_email_setup(self, extra_modules):
        """Test email setup command."""
        self._call_handler("email", extra_modules)
        extra_modules['email'].get_setup_instructions.assert_called()
    
    def test_github_status(self, extra_modules):
        """Test github status command."""
        self._call_handler("github", extra_modules)
        extra_modules['github'].get_status.assert_called()
    
    def test_github_prs(self, extra_modules):
        """Test github PR command."""
        self._call_handler("github pr", extra_modules)
        extra_modules['github'].get_pull_requests.assert_called()
    
    def test_github_issues(self, extra_modules):
        """Test github issues command."""
        self._call_handler("github issues", extra_modules)
        extra_modules['github'].get_issues.assert_called()
    
    def test_pass_setup(self, extra_modules):
        """Test password setup command."""
        self._call_handler("pass setup mysecret", extra_modules)
        extra_modules['passwords'].setup_master_password.assert_called()
    
    def test_pass_unlock(self, extra_modules):
        """Test password unlock command."""
        self._call_handler("pass unlock mysecret", extra_modules)
        extra_modules['passwords'].unlock.assert_called()
    
    def test_pass_lock(self, extra_modules):
        """Test password lock command."""
        self._call_handler("pass lock", extra_modules)
        extra_modules['passwords'].lock.assert_called()
    
    def test_pass_list(self, extra_modules):
        """Test password list command."""
        self._call_handler("pass list", extra_modules)
        extra_modules['passwords'].list_services.assert_called()
    
    def test_dev_roadmap(self, extra_modules):
        """Test dev roadmap command."""
        self._call_handler("roadmap", extra_modules)
        extra_modules['prioritize'].get_roadmap.assert_called()
    
    def test_dev_add_feature(self, extra_modules):
        """Test dev add feature command."""
        self._call_handler("dev add My Feature must", extra_modules)
        extra_modules['prioritize'].add_feature.assert_called()


class TestHandlersChallengeAndConfig:
    """Tests for challenge, config, curiosity, samples commands."""
    
    @pytest.fixture
    def challenge_modules(self):
        """Create module mocks for challenge/config tests."""
        return {
            'aura': Mock(),
            'pc': Mock(get_quote=Mock(return_value={"quote": "Test", "author": "Test"})),
            'sc': Mock(),
            'quiz': Mock(score=4),
            'accounting': Mock(),
            'habits': Mock(get_daily_challenge=Mock(return_value="Challenge"),
                          get_achievements=Mock(return_value="Achievements")),
            'monetize': Mock(assign_variant=Mock(return_value="A"),
                            analyze_test=Mock(return_value="Analysis"),
                            list_tests=Mock(return_value="Tests"),
                            get_dashboard_text=Mock(return_value="Dashboard")),
            'curiosity': Mock(generate_what_if=Mock(return_value="WhatIf"),
                             thought_experiment=Mock(return_value="Experiment"),
                             creative_mashup=Mock(return_value="Mashup"),
                             get_daily_curiosity=Mock(return_value="Daily"),
                             random_spark=Mock(return_value="Spark")),
            'samples': Mock(get_onboarding_tour=Mock(return_value=[
                {"step": 1, "title": "Test", "command": "test", "description": "Desc"}
            ]),
                           get_random=Mock(return_value="Sample"),
                           get_all_categories=Mock(return_value=["cat1", "cat2"])),
            'config': Mock(set=Mock(return_value="Set"),
                          get=Mock(return_value="Config"),
                          export_config=Mock(return_value="Configs")),
            'analytics': Mock(log_event=Mock(), generate_ai_insights=Mock(return_value="Insights")),
        }
    
    def _call_handler(self, cmd, modules):
        """Helper to call handle_command with mocks."""
        from jarvis.handlers import handle_command
        kwargs = {k: v for k, v in modules.items() 
                  if k not in ('aura', 'pc', 'sc', 'quiz', 'accounting')}
        with patch('jarvis.handlers.check_first_run', return_value=None), \
             patch('jarvis.handlers.expand_alias', side_effect=lambda x: x), \
             patch('jarvis.handlers.log_usage'), \
             patch('jarvis.handlers.handle_shortcut', return_value=None), \
             patch('jarvis.handlers.is_simple_mode', return_value=False):
            return handle_command(cmd, modules['aura'], modules['pc'], modules['sc'],
                                 modules['quiz'], modules['accounting'], **kwargs)
    
    def test_challenge_daily(self, challenge_modules):
        """Test challenge daily command."""
        self._call_handler("challenge daily", challenge_modules)
        challenge_modules['habits'].get_daily_challenge.assert_called()
    
    def test_achievements(self, challenge_modules):
        """Test achievements command."""
        self._call_handler("achievements", challenge_modules)
        challenge_modules['habits'].get_achievements.assert_called()
    
    def test_test_assign(self, challenge_modules):
        """Test AB test assign command."""
        self._call_handler("test assign mytest", challenge_modules)
        challenge_modules['monetize'].assign_variant.assert_called()
    
    def test_test_analyze(self, challenge_modules):
        """Test AB test analyze command."""
        self._call_handler("test analyze mytest", challenge_modules)
        challenge_modules['monetize'].analyze_test.assert_called()
    
    def test_test_list(self, challenge_modules):
        """Test AB test list command."""
        self._call_handler("test list", challenge_modules)
        challenge_modules['monetize'].list_tests.assert_called()
    
    def test_generate_insights(self, challenge_modules):
        """Test insights generate command."""
        self._call_handler("insights generate", challenge_modules)
        challenge_modules['analytics'].generate_ai_insights.assert_called()
    
    def test_curiosity_whatif(self, challenge_modules):
        """Test curiosity what if command."""
        self._call_handler("curiosity whatif", challenge_modules)
        challenge_modules['curiosity'].generate_what_if.assert_called()
    
    def test_curiosity_experiment(self, challenge_modules):
        """Test curiosity experiment command."""
        self._call_handler("curiosity experiment", challenge_modules)
        challenge_modules['curiosity'].thought_experiment.assert_called()
    
    def test_curiosity_mashup(self, challenge_modules):
        """Test curiosity mashup command."""
        self._call_handler("curiosity mashup", challenge_modules)
        challenge_modules['curiosity'].creative_mashup.assert_called()
    
    def test_curiosity_daily(self, challenge_modules):
        """Test curiosity daily command."""
        self._call_handler("curiosity daily", challenge_modules)
        challenge_modules['curiosity'].get_daily_curiosity.assert_called()
    
    def test_curiosity_spark(self, challenge_modules):
        """Test curiosity spark command."""
        self._call_handler("curiosity", challenge_modules)
        challenge_modules['curiosity'].random_spark.assert_called()
    
    def test_sample_tour(self, challenge_modules):
        """Test sample tour command."""
        result = self._call_handler("sample tour", challenge_modules)
        challenge_modules['samples'].get_onboarding_tour.assert_called()
    
    def test_sample_random(self, challenge_modules):
        """Test sample random command."""
        self._call_handler("sample random productivity", challenge_modules)
        challenge_modules['samples'].get_random.assert_called()
    
    def test_sample_list(self, challenge_modules):
        """Test sample list command."""
        self._call_handler("sample", challenge_modules)
        challenge_modules['samples'].get_all_categories.assert_called()
    
    def test_config_set(self, challenge_modules):
        """Test config set command."""
        self._call_handler("config update key value", challenge_modules)
        challenge_modules['config'].set.assert_called()
    
    def test_config_get(self, challenge_modules):
        """Test config get command."""
        self._call_handler("config get mykey", challenge_modules)
        challenge_modules['config'].get.assert_called()
    
    def test_config_show(self, challenge_modules):
        """Test config show command."""
        self._call_handler("config show", challenge_modules)
        challenge_modules['config'].export_config.assert_called()


class TestVectorSearch:
    """Tests for VectorSearch - targeting 60%+ coverage."""
    
    @pytest.fixture
    def vector_search(self):
        """Create VectorSearch with mocked ChromaDB."""
        with patch.dict('sys.modules', {'chromadb': MagicMock(), 'chromadb.config': MagicMock()}):
            from jarvis.classes.vector_search import VectorSearch
            vs = VectorSearch()
            vs.client = Mock()
            vs.collection = Mock()
            vs.collection.count.return_value = 42
            vs.collection.query.return_value = {
                'documents': [["User: hello\nAssistant: Hi there!"]],
                'metadatas': [[{"timestamp": "2025-01-01 10:00"}]]
            }
            return vs
    
    def test_add_conversation_success(self, vector_search):
        """Test adding a conversation."""
        result = vector_search.add_conversation("Hello", "Hi there!")
        assert result == True
        vector_search.collection.add.assert_called_once()
    
    def test_add_conversation_with_id(self, vector_search):
        """Test adding a conversation with custom ID."""
        result = vector_search.add_conversation("Hello", "Hi!", "conv-123")
        assert result == True
    
    def test_add_conversation_no_collection(self, vector_search):
        """Test add fails when collection is None."""
        vector_search.collection = None
        result = vector_search.add_conversation("Hello", "Hi!")
        assert result == False
    
    def test_add_conversation_exception(self, vector_search):
        """Test add handles exceptions."""
        vector_search.collection.add.side_effect = Exception("DB Error")
        result = vector_search.add_conversation("Hello", "Hi!")
        assert result == False
    
    def test_batch_add_success(self, vector_search):
        """Test batch adding conversations."""
        convos = [("Q1", "A1", "id1"), ("Q2", "A2", "id2")]
        result = vector_search.batch_add_conversations(convos)
        assert result == 2
    
    def test_batch_add_no_collection(self, vector_search):
        """Test batch add with no collection."""
        vector_search.collection = None
        result = vector_search.batch_add_conversations([("Q", "A", None)])
        assert result == 0
    
    def test_search_success(self, vector_search):
        """Test search returns formatted results."""
        result = vector_search.search("hello")
        assert "Found" in result
        assert "Result 1" in result
    
    def test_search_no_results(self, vector_search):
        """Test search with no results."""
        vector_search.collection.query.return_value = {'documents': [[]], 'metadatas': [[]]}
        result = vector_search.search("nonexistent")
        assert "No matching" in result
    
    def test_search_no_collection(self, vector_search):
        """Test search when collection unavailable."""
        vector_search.collection = None
        result = vector_search.search_cached("test", 5)
        assert "not available" in result
    
    def test_get_stats(self, vector_search):
        """Test getting database stats."""
        result = vector_search.get_stats()
        assert "42" in result
        assert "Vector Database Stats" in result
    
    def test_get_stats_no_collection(self, vector_search):
        """Test stats when collection unavailable."""
        vector_search.collection = None
        result = vector_search.get_stats()
        assert "not available" in result
    
    def test_clear_success(self, vector_search):
        """Test clearing the database."""
        vector_search.client.create_collection.return_value = Mock()
        result = vector_search.clear()
        assert "cleared successfully" in result
    
    def test_clear_no_collection(self, vector_search):
        """Test clear when collection unavailable."""
        vector_search.collection = None
        result = vector_search.clear()
        assert "not available" in result
    
    def test_tokenize(self, vector_search):
        """Test tokenization."""
        tokens = vector_search._tokenize("Hello World! Test 123")
        assert "hello" in tokens
        assert "world" in tokens
        assert "test" in tokens
    
    def test_cosine_similarity(self, vector_search):
        """Test cosine similarity calculation."""
        vec1 = Counter(["hello", "world"])
        vec2 = Counter(["hello", "world"])
        sim = vector_search._cosine_similarity(vec1, vec2)
        assert sim == pytest.approx(1.0)
    
    def test_cosine_similarity_zero(self, vector_search):
        """Test cosine similarity with no overlap."""
        vec1 = Counter(["hello"])
        vec2 = Counter(["goodbye"])
        sim = vector_search._cosine_similarity(vec1, vec2)
        assert sim == 0.0
    
    def test_parallel_similarity_empty(self, vector_search):
        """Test parallel similarity with empty docs."""
        result = vector_search.parallel_similarity_search("query", [])
        assert result == []
    
    def test_parallel_similarity_small_batch(self, vector_search):
        """Test parallel similarity with small batch (no multiprocessing)."""
        docs = ["hello world", "goodbye world", "hello there"]
        result = vector_search.parallel_similarity_search("hello", docs, top_k=2, use_multiprocessing=False)
        assert len(result) <= 2
        assert all(isinstance(r, tuple) for r in result)


class TestPluginManager:
    """Tests for PluginManager - targeting 60%+ coverage."""
    
    @pytest.fixture
    def plugin_manager(self, tmp_path, monkeypatch):
        """Create PluginManager with temp directory."""
        monkeypatch.chdir(tmp_path)
        from jarvis.classes.plugin_manager import PluginManager
        pm = PluginManager(str(tmp_path / "plugins"))
        yield pm
        registry_file = tmp_path / "plugins" / "registry.json"
        if registry_file.exists():
            registry_file.unlink()
    
    def test_register_plugin(self, plugin_manager):
        """Test registering a new plugin."""
        result = plugin_manager.register_plugin("test-plugin", "1.0.0", "main.py", ["read"])
        assert result["name"] == "test-plugin"
        assert result["version"] == "1.0.0"
        assert result["verified"] == False
    
    def test_register_plugin_no_permissions(self, plugin_manager):
        """Test registering plugin with no permissions."""
        result = plugin_manager.register_plugin("simple", "0.1.0", "run.py")
        assert result["permissions"] == []
    
    def test_list_plugins_empty(self, plugin_manager):
        """Test listing plugins when registry is empty."""
        result = plugin_manager.list_plugins()
        assert result == []
    
    def test_list_plugins_all(self, plugin_manager):
        """Test listing all plugins."""
        plugin_manager.register_plugin("p1", "1.0", "a.py")
        plugin_manager.register_plugin("p2", "2.0", "b.py")
        result = plugin_manager.list_plugins()
        assert len(result) == 2
    
    def test_list_plugins_enabled_only(self, plugin_manager):
        """Test listing only enabled plugins."""
        plugin_manager.register_plugin("p1", "1.0", "a.py")
        result = plugin_manager.list_plugins(enabled_only=True)
        assert len(result) == 0
    
    def test_security_scan_not_found(self, plugin_manager):
        """Test security scan on non-existent plugin."""
        result = plugin_manager.security_scan("nonexistent")
        assert result["error"] == "Plugin not found"
        assert result["passed"] == False
    
    def test_security_scan_no_code(self, plugin_manager):
        """Test security scan when plugin has no code."""
        plugin_manager.register_plugin("empty", "1.0", "main.py")
        result = plugin_manager.security_scan("empty")
        assert result["passed"] == True
        assert "No code to scan" in result.get("note", "")
    
    @patch('subprocess.run')
    def test_security_scan_with_bandit(self, mock_run, plugin_manager, tmp_path):
        """Test security scan with bandit available."""
        plugin_manager.register_plugin("safe", "1.0", "main.py")
        plugin_dir = tmp_path / "plugins" / "safe"
        plugin_dir.mkdir()
        (plugin_dir / "main.py").write_text("print('hello')")
        
        mock_run.return_value = Mock(
            stdout=json.dumps({"results": []}),
            returncode=0
        )
        result = plugin_manager.security_scan("safe")
        assert result["passed"] == True
    
    @patch('subprocess.run', side_effect=FileNotFoundError)
    def test_security_scan_offline(self, mock_run, plugin_manager, tmp_path):
        """Test security scan in offline mode (bandit not available)."""
        plugin_manager.register_plugin("offline", "1.0", "main.py")
        plugin_dir = tmp_path / "plugins" / "offline"
        plugin_dir.mkdir()
        (plugin_dir / "main.py").write_text("x = 1")
        
        result = plugin_manager.security_scan("offline")
        assert result["passed"] == True
        assert "Offline mode" in result.get("note", "")
    
    def test_enable_plugin_not_verified(self, plugin_manager):
        """Test enabling unverified plugin fails."""
        plugin_manager.register_plugin("unverified", "1.0", "main.py")
        result = plugin_manager.enable_plugin("unverified")
        assert result == False
    
    def test_enable_plugin_verified(self, plugin_manager):
        """Test enabling verified plugin succeeds."""
        plugin_manager.register_plugin("verified", "1.0", "main.py")
        plugin_manager.registry["verified"]["verified"] = True
        result = plugin_manager.enable_plugin("verified")
        assert result == True
        assert plugin_manager.registry["verified"]["enabled"] == True
    
    def test_disable_plugin(self, plugin_manager):
        """Test disabling a plugin."""
        plugin_manager.register_plugin("active", "1.0", "main.py")
        plugin_manager.registry["active"]["enabled"] = True
        result = plugin_manager.disable_plugin("active")
        assert result == True
        assert plugin_manager.registry["active"]["enabled"] == False
    
    def test_disable_nonexistent(self, plugin_manager):
        """Test disabling non-existent plugin."""
        result = plugin_manager.disable_plugin("ghost")
        assert result == False
    
    def test_verify_plugin_success(self, plugin_manager):
        """Test verifying a plugin (no code to scan)."""
        plugin_manager.register_plugin("clean", "1.0", "main.py")
        result = plugin_manager.verify_plugin("clean")
        assert result == True
        assert plugin_manager.registry["clean"]["verified"] == True
    
    def test_verify_nonexistent(self, plugin_manager):
        """Test verifying non-existent plugin."""
        result = plugin_manager.verify_plugin("missing")
        assert result == False
    
    def test_load_existing_registry(self, tmp_path, monkeypatch):
        """Test loading existing registry from disk."""
        monkeypatch.chdir(tmp_path)
        plugins_dir = tmp_path / "plugins"
        plugins_dir.mkdir()
        registry = {"existing": {"name": "existing", "version": "1.0"}}
        (plugins_dir / "registry.json").write_text(json.dumps(registry))
        
        from jarvis.classes.plugin_manager import PluginManager
        pm = PluginManager(str(plugins_dir))
        assert "existing" in pm.registry
