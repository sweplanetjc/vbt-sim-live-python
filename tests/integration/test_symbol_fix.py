"""Quick test to verify symbol mapping is working."""

import os
import sys

# Add project root to path for imports
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "../.."))

from logging_system import get_logger
from scanner.databento_live_feed import DatabentoLiveFeed

logger = get_logger(__name__)

received_bars = []


def on_bar(bar):
    """Callback for 1-minute bars."""
    received_bars.append(bar)
    print(
        f"✓ Got 1-minute bar: {bar['symbol']} @ {bar['close']:.2f} (time: {bar['date']})"
    )


def main():
    """Main function to run the symbol mapping test."""
    # Get API key from environment
    api_key = os.getenv("DATABENTO_API_KEY")
    if not api_key:
        print("ERROR: DATABENTO_API_KEY environment variable not set")
        sys.exit(1)

    # Configure feed
    config = {
        "api_key": api_key,
        "dataset": "GLBX.MDP3",
        "symbols": ["ES.c.0", "NQ.c.0"],
        "schema": "ohlcv-1s",
        "replay_hours": 24,
    }

    print("Testing symbol mapping fix...")
    print("=" * 80)
    print("Waiting for 1-minute bars (this takes at least 60 seconds)...")
    print("=" * 80)

    feed = None
    try:
        feed = DatabentoLiveFeed(
            api_key=config["api_key"],
            dataset=config["dataset"],
            symbols=config["symbols"],
            schema=config["schema"],
            replay_hours=config["replay_hours"],
            on_1min_bar=on_bar,
        )

        # Run for a limited time
        import threading
        import time

        def run_feed():
            try:
                feed.start()
            except Exception as e:
                print(f"Feed error: {e}")

        thread = threading.Thread(target=run_feed, daemon=True)
        thread.start()

        # Wait 2 minutes
        time.sleep(120)

        print("\n" + "=" * 80)
        print(f"Test complete! Received {len(received_bars)} 1-minute bars:")
        for bar in received_bars[:5]:  # Show first 5
            print(f"  - {bar['symbol']}: {bar['close']:.2f}")
        print("=" * 80)

    except Exception as e:
        print(f"Error: {type(e).__name__}: {e}")
        logger.exception("Symbol fix test failed with exception")
    finally:
        if feed:
            feed.stop()


if __name__ == "__main__":
    main()
