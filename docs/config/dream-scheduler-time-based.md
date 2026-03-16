# Dream Scheduler Configuration with Time-Based Execution

This configuration optimizes EverMemOS Dream Scheduler to avoid conflicts with OpenClaw LCM session compression.

## 📋 Configuration Overview

| Dream Type | Interval | Execution Window | Rationale |
|------------|----------|------------------|-----------|
| **Review** | 1 hour | 3:00 - 6:00 AM (UTC+8) | Low-traffic period, consolidates memories |
| **Integration** | 4 hours | 3:00 - 6:00 AM (UTC+8) | Merges similar memories, avoids peak hours |
| **Association** | 24 hours | 4:00 - 5:00 AM (UTC+8) | Deep analysis, requires max compute resources |

## 🎯 Key Principles

1. **Avoid User Activity Hours**: No heavy processing during 7:00 AM - 10:00 PM (peak user activity)
2. **Maximize Compute Efficiency**: Schedule heavy tasks during low-demand periods
3. **Prevent Resource Conflicts**: Stagger Dream Scheduler with OpenClaw LCM compression
4. **Maintain Responsiveness**: Ensure user can always get quick responses

## ⚙️ Configuration Format

```yaml
# In config.json or environment variables:
DREAM_SCHEDULER_CONFIG: "{
  \"review\": {\"interval_minutes\": 60, \"enabled\": true, \"execution_window\": {\"start\": \"03:00\", \"end\": \"06:00\"}},
  \"integration\": {\"interval_minutes\": 240, \"enabled\": true, \"execution_window\": {\"start\": \"03:00\", \"end\": \"06:00\"}},
  \"association\": {\"interval_minutes\": 1440, \"enabled\": true, \"execution_window\": {\"start\": \"04:00\", \"end\": \"05:00\"}}
}"
```

## 🔧 Implementation Notes

- All times are in **Asia/Shanghai timezone (UTC+8)**
- If current time is outside execution window, task is skipped
- Tasks resume automatically when back in window
- Logs show reason for skipped execution

## 📊 Monitoring

Check dream_scheduler_status endpoint for real-time execution metrics.
