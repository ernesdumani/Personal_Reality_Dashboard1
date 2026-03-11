"""Analysis and scoring for Personal Reality Dashboard."""

from typing import List, Dict, Any
import re
from collections import Counter


class Analyzer:
    """Computes energy, productivity, and predictions from entries."""

    # Stress and burnout keywords
    STRESS_WORDS = {
        'stress', 'stressed', 'overwhelmed', 'anxious', 'worried', 'tired', 'exhausted',
        'burnout', 'burnt out', 'overworked', 'pressure', 'deadline', 'rushed',
        'frustrated', 'angry', 'irritated', 'sleepless', 'insomnia'
    }

    # Positive keywords
    POSITIVE_WORDS = {
        'happy', 'great', 'excellent', 'amazing', 'wonderful', 'fantastic', 'good',
        'positive', 'energized', 'motivated', 'productive', 'accomplished', 'proud',
        'relaxed', 'peaceful', 'calm', 'grateful', 'thankful', 'loved', 'successful'
    }

    @staticmethod
    def energy_score(
        sleep_hours: float,
        mood: float,
        study_hours: float,
        screen_time: float,
    ) -> float:
        """
        energy = (sleep_hours * 0.4) + (mood * 0.4) + (study_hours * 0.2) - (screen_time * 0.2)
        """
        return round(
            (sleep_hours * 0.4)
            + (mood * 0.4)
            + (study_hours * 0.2)
            - (screen_time * 0.2),
            2,
        )

    @staticmethod
    def productivity_score(study_hours: float, screen_time: float) -> float:
        """productivity = study_hours - (screen_time * 0.5)"""
        return round(study_hours - (screen_time * 0.5), 2)

    @staticmethod
    def predict_tomorrow_energy(energy_scores: List[float]) -> float:
        """Predict tomorrow's energy as average of last 3 energy scores."""
        if not energy_scores:
            return 0.0
        last_three = energy_scores[-3:]
        return round(sum(last_three) / len(last_three), 2)

    @staticmethod
    def entry_to_energy(entry: Dict[str, Any]) -> float:
        """Compute energy score from an entry dict."""
        return Analyzer.energy_score(
            entry.get("sleep_hours", 0),
            entry.get("mood", 0),
            entry.get("study_hours", 0),
            entry.get("screen_time", 0),
        )

    @staticmethod
    def entry_to_productivity(entry: Dict[str, Any]) -> float:
        """Compute productivity from an entry dict."""
        return Analyzer.productivity_score(
            entry.get("study_hours", 0),
            entry.get("screen_time", 0),
        )

    @staticmethod
    def analyze_journal_sentiment(journal_text: str) -> Dict[str, Any]:
        """Analyze sentiment and keywords in journal text."""
        if not journal_text:
            return {"sentiment": "neutral", "stress_count": 0, "positive_count": 0, "word_count": 0}

        text_lower = journal_text.lower()
        words = re.findall(r'\b\w+\b', text_lower)

        stress_count = sum(1 for word in words if word in Analyzer.STRESS_WORDS)
        positive_count = sum(1 for word in words if word in Analyzer.POSITIVE_WORDS)

        # Determine overall sentiment
        if stress_count > positive_count + 2:
            sentiment = "negative"
        elif positive_count > stress_count + 2:
            sentiment = "positive"
        else:
            sentiment = "neutral"

        return {
            "sentiment": sentiment,
            "stress_count": stress_count,
            "positive_count": positive_count,
            "word_count": len(words)
        }

    @staticmethod
    def smart_insights(entries: List[Dict[str, Any]]) -> List[str]:
        """Generate smart insights from journal entries and patterns."""
        insights = []

        if not entries:
            return ["No entries yet. Start journaling to get personalized insights!"]

        # Analyze mood patterns
        moods = [entry.get("mood", 5) for entry in entries if entry.get("mood")]
        if moods:
            avg_mood = sum(moods) / len(moods)
            if avg_mood > 7:
                insights.append("🎉 Your average mood is quite positive! Keep up the good habits.")
            elif avg_mood < 4:
                insights.append("😔 Your mood seems low. Consider talking to someone or trying relaxation techniques.")

        # Analyze sleep patterns
        sleep_hours = [entry.get("sleep_hours", 0) for entry in entries if entry.get("sleep_hours")]
        if sleep_hours:
            avg_sleep = sum(sleep_hours) / len(sleep_hours)
            if avg_sleep < 6:
                insights.append("💤 You're getting less than 6 hours of sleep on average. Try to improve your sleep schedule.")
            elif avg_sleep > 9:
                insights.append("😴 You're getting plenty of sleep! That's great for your well-being.")

        # Analyze journal sentiment
        sentiments = []
        stress_mentions = 0
        positive_mentions = 0

        for entry in entries:
            journal_text = entry.get("journal_text", "")
            if journal_text:
                analysis = Analyzer.analyze_journal_sentiment(journal_text)
                sentiments.append(analysis["sentiment"])
                stress_mentions += analysis["stress_count"]
                positive_mentions += analysis["positive_count"]

        if sentiments:
            stress_ratio = sentiments.count("negative") / len(sentiments)
            positive_ratio = sentiments.count("positive") / len(sentiments)

            if stress_ratio > 0.4:
                insights.append("⚠️ You frequently mention stress in your journal. Consider stress management techniques.")
            if positive_ratio > 0.6:
                insights.append("🌟 Your journal shows a positive outlook! Keep focusing on what brings you joy.")

        # Productivity insights
        productivity_scores = [Analyzer.entry_to_productivity(entry) for entry in entries]
        if productivity_scores:
            avg_productivity = sum(productivity_scores) / len(productivity_scores)
            if avg_productivity < 0:
                insights.append("📚 Your screen time might be affecting productivity. Try reducing distractions during study time.")

        return insights

    @staticmethod
    def burnout_monitor(entries: List[Dict[str, Any]]) -> Dict[str, Any]:
        """Monitor for burnout indicators and provide warnings."""
        if not entries:
            return {"risk_level": "low", "warnings": [], "recommendations": []}

        # Check recent entries (last 7 days if available)
        recent_entries = entries[-7:] if len(entries) >= 7 else entries

        warnings = []
        recommendations = []

        # Low mood indicator
        low_mood_count = sum(1 for entry in recent_entries if entry.get("mood", 5) < 4)
        if low_mood_count >= 3:
            warnings.append("Multiple days of low mood detected")
            recommendations.append("Take a break and engage in enjoyable activities")

        # Low sleep indicator
        low_sleep_count = sum(1 for entry in recent_entries if entry.get("sleep_hours", 7) < 6)
        if low_sleep_count >= 4:
            warnings.append("Consistently low sleep hours")
            recommendations.append("Prioritize sleep - aim for 7-9 hours per night")

        # High screen time indicator
        high_screen_count = sum(1 for entry in recent_entries if entry.get("screen_time", 0) > 8)
        if high_screen_count >= 4:
            warnings.append("Excessive screen time detected")
            recommendations.append("Take regular screen breaks and spend time outdoors")

        # Journal stress analysis
        stress_indicators = 0
        for entry in recent_entries:
            journal_text = entry.get("journal_text", "")
            if journal_text:
                analysis = Analyzer.analyze_journal_sentiment(journal_text)
                stress_indicators += analysis["stress_count"]

        if stress_indicators >= 5:
            warnings.append("High stress mentions in recent journal entries")
            recommendations.append("Practice mindfulness or meditation")

        # Determine risk level
        warning_count = len(warnings)
        if warning_count >= 3:
            risk_level = "high"
        elif warning_count >= 2:
            risk_level = "medium"
        elif warning_count >= 1:
            risk_level = "low"
        else:
            risk_level = "low"

        return {
            "risk_level": risk_level,
            "warnings": warnings,
            "recommendations": recommendations
        }

    @staticmethod
    def performance_optimization(entries: List[Dict[str, Any]]) -> List[str]:
        """Suggest productivity improvements based on activity patterns."""
        suggestions = []

        if not entries:
            return ["Start tracking your activities to get personalized optimization suggestions!"]

        # Analyze study patterns
        study_hours = [entry.get("study_hours", 0) for entry in entries]
        screen_times = [entry.get("screen_time", 0) for entry in entries]
        sleep_hours = [entry.get("sleep_hours", 0) for entry in entries]
        moods = [entry.get("mood", 5) for entry in entries]

        if study_hours and screen_times:
            avg_study = sum(study_hours) / len(study_hours)
            avg_screen = sum(screen_times) / len(screen_times)

            if avg_screen > avg_study * 2:
                suggestions.append("📱 Reduce screen time - it's currently double your study time. Try the 20-20-20 rule.")

        # Sleep and productivity correlation
        if len(entries) >= 5:
            # Check if better sleep correlates with better mood/productivity
            high_sleep_entries = [e for e in entries if e.get("sleep_hours", 0) >= 7]
            low_sleep_entries = [e for e in entries if e.get("sleep_hours", 0) < 7]

            if high_sleep_entries and low_sleep_entries:
                high_sleep_mood = sum(e.get("mood", 5) for e in high_sleep_entries) / len(high_sleep_entries)
                low_sleep_mood = sum(e.get("mood", 5) for e in low_sleep_entries) / len(low_sleep_entries)

                if high_sleep_mood > low_sleep_mood + 1:
                    suggestions.append("😴 Better sleep leads to better mood. Prioritize sleep for improved well-being.")

        # Peak productivity times (based on study hours)
        if len(entries) >= 7:
            # Simple heuristic: if study hours are higher on certain days
            weekday_study = []
            weekend_study = []

            for entry in entries:
                # Assuming date format, check if it's weekend (simple heuristic)
                try:
                    from datetime import datetime
                    date_obj = datetime.fromisoformat(entry.get("date", ""))
                    if date_obj.weekday() >= 5:  # Saturday = 5, Sunday = 6
                        weekend_study.append(entry.get("study_hours", 0))
                    else:
                        weekday_study.append(entry.get("study_hours", 0))
                except:
                    continue

            if weekday_study and weekend_study:
                avg_weekday = sum(weekday_study) / len(weekday_study)
                avg_weekend = sum(weekend_study) / len(weekend_study)

                if avg_weekday > avg_weekend + 1:
                    suggestions.append("📅 You're more productive on weekdays. Use weekends for rest and recharging.")
                elif avg_weekend > avg_weekday + 1:
                    suggestions.append("🏖️ You study more on weekends. Consider balancing your schedule.")

        # Energy optimization
        energy_scores = [Analyzer.entry_to_energy(entry) for entry in entries]
        if energy_scores:
            low_energy_days = sum(1 for score in energy_scores if score < 5)
            if low_energy_days > len(energy_scores) * 0.3:
                suggestions.append("⚡ Many days show low energy. Focus on sleep, nutrition, and exercise.")

        return suggestions
    """Computes energy, productivity, and predictions from entries."""

    @staticmethod
    def energy_score(
        sleep_hours: float,
        mood: float,
        study_hours: float,
        screen_time: float,
    ) -> float:
        """
        energy = (sleep_hours * 0.4) + (mood * 0.4) + (study_hours * 0.2) - (screen_time * 0.2)
        """
        return round(
            (sleep_hours * 0.4)
            + (mood * 0.4)
            + (study_hours * 0.2)
            - (screen_time * 0.2),
            2,
        )

    @staticmethod
    def productivity_score(study_hours: float, screen_time: float) -> float:
        """productivity = study_hours - (screen_time * 0.5)"""
        return round(study_hours - (screen_time * 0.5), 2)

    @staticmethod
    def predict_tomorrow_energy(energy_scores: List[float]) -> float:
        """Predict tomorrow's energy as average of last 3 energy scores."""
        if not energy_scores:
            return 0.0
        last_three = energy_scores[-3:]
        return round(sum(last_three) / len(last_three), 2)

    @staticmethod
    def entry_to_energy(entry: Dict[str, Any]) -> float:
        """Compute energy score from an entry dict."""
        return Analyzer.energy_score(
            entry.get("sleep_hours", 0),
            entry.get("mood", 0),
            entry.get("study_hours", 0),
            entry.get("screen_time", 0),
        )

    @staticmethod
    def entry_to_productivity(entry: Dict[str, Any]) -> float:
        """Compute productivity from an entry dict."""
        return Analyzer.productivity_score(
            entry.get("study_hours", 0),
            entry.get("screen_time", 0),
        )
