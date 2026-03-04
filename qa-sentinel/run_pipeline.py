"""
QA-Sentinel — Full Training Pipeline
Run the complete pipeline: scrape → clean → prepare → train → evaluate
"""

import sys
import time
import argparse
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(PROJECT_ROOT))


def print_banner():
    print("""
╔══════════════════════════════════════════════════════╗
║                 🛡️  QA-Sentinel                      ║
║            Full Training Pipeline                    ║
╚══════════════════════════════════════════════════════╝
    """)


def step(num, title):
    print(f"\n{'='*60}")
    print(f"  Step {num}: {title}")
    print(f"{'='*60}\n")


def run_scraper(skip_scrape=False):
    """Step 1: Scrape QA data from the web"""
    step(1, "🌐 Scraping QA Data")

    if skip_scrape:
        print("⏭️  Skipping scraper (--skip-scrape flag)")
        return

    from scraper.scrape_qa_sites import run_full_scrape

    start = time.time()
    results = run_full_scrape()
    elapsed = time.time() - start

    total = sum(len(v) for v in results.values()) if isinstance(results, dict) else 0
    print(f"\n✅ Scraped {total} documents in {elapsed:.1f}s")


def run_cleaner():
    """Step 2: Clean scraped data"""
    step(2, "🧹 Cleaning Data")

    from scraper.clean_data import clean_all_raw_data

    start = time.time()
    stats = clean_all_raw_data()
    elapsed = time.time() - start

    print(f"\n✅ Cleaned data in {elapsed:.1f}s")
    if stats:
        print(f"   Original: {stats.get('original_count', '?')} docs")
        print(f"   After cleaning: {stats.get('cleaned_count', '?')} docs")


def run_prepare_dataset():
    """Step 3: Prepare training dataset"""
    step(3, "📝 Preparing Training Dataset")

    from training.prepare_dataset import build_training_dataset

    start = time.time()
    stats = build_training_dataset()
    elapsed = time.time() - start

    print(f"\n✅ Dataset prepared in {elapsed:.1f}s")
    if stats:
        print(f"   Training examples: {stats.get('train_count', '?')}")
        print(f"   Validation examples: {stats.get('val_count', '?')}")


def run_training(resume=False):
    """Step 4: Fine-tune the model"""
    step(4, "🧠 Fine-Tuning Model (QLoRA)")

    from training.train import train

    print("⚠️  This step requires a GPU with at least 16GB VRAM")
    print("   Training may take 2-6 hours depending on dataset size\n")

    start = time.time()
    train()
    elapsed = time.time() - start

    hours = elapsed / 3600
    print(f"\n✅ Training completed in {hours:.1f} hours")


def run_evaluation():
    """Step 5: Evaluate the model"""
    step(5, "📊 Evaluating Model")

    from training.evaluate import run_full_evaluation

    start = time.time()
    results = run_full_evaluation()
    elapsed = time.time() - start

    print(f"\n✅ Evaluation completed in {elapsed:.1f}s")
    if results:
        passed = sum(1 for r in results if r.get("passed", False))
        total = len(results)
        print(f"   Results: {passed}/{total} tests passed ({passed/total*100:.0f}%)")


def main():
    parser = argparse.ArgumentParser(description="QA-Sentinel Training Pipeline")
    parser.add_argument("--skip-scrape", action="store_true",
                        help="Skip web scraping (use existing data)")
    parser.add_argument("--skip-clean", action="store_true",
                        help="Skip data cleaning")
    parser.add_argument("--skip-train", action="store_true",
                        help="Skip model training (use existing model)")
    parser.add_argument("--only-prepare", action="store_true",
                        help="Only prepare dataset, skip everything else")
    parser.add_argument("--only-eval", action="store_true",
                        help="Only run evaluation")
    parser.add_argument("--only-scrape", action="store_true",
                        help="Only run scraping and cleaning")

    args = parser.parse_args()

    print_banner()
    pipeline_start = time.time()

    try:
        if args.only_eval:
            run_evaluation()
        elif args.only_prepare:
            run_prepare_dataset()
        elif args.only_scrape:
            run_scraper()
            run_cleaner()
        else:
            # Full pipeline
            run_scraper(skip_scrape=args.skip_scrape)

            if not args.skip_clean:
                run_cleaner()

            run_prepare_dataset()

            if not args.skip_train:
                run_training()

            run_evaluation()

        total_elapsed = time.time() - pipeline_start
        hours = total_elapsed / 3600

        print(f"\n{'='*60}")
        print(f"  🎉 Pipeline Complete! Total time: {hours:.1f} hours")
        print(f"{'='*60}\n")

    except KeyboardInterrupt:
        print("\n\n⚠️  Pipeline interrupted by user")
        sys.exit(1)
    except Exception as e:
        print(f"\n\n❌ Pipeline failed: {e}")
        import traceback
        traceback.print_exc()
        sys.exit(1)


if __name__ == "__main__":
    main()
