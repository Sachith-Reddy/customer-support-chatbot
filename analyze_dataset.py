import sys
import os
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from src.dataset_processor import DatasetProcessor
import json

def main():
    """Analyze and process Kaggle customer support dataset"""
    
    print("=" * 60)
    print("KAGGLE DATASET PROCESSOR")
    print("=" * 60)
    print()
    
    # Load dataset (adjust path and column names based on your dataset)
    csv_path = 'data/customer_support.csv'  # Change this to your actual file
    
    processor = DatasetProcessor(csv_path)
    
    if processor.df.empty:
        print("❌ No data loaded. Please check the file path.")
        print(f"📁 Looking for: {csv_path}")
        print("\n💡 To fix:")
        print("1. Download customer support dataset from Kaggle")
        print("2. Place CSV file in data/ folder")
        print("3. Update csv_path in this script")
        return
    
    print("\n📊 DATA EXPLORATION")
    print("-" * 60)
    stats = processor.explore_data()
    print(f"Total rows: {stats['total_rows']}")
    print(f"Columns: {stats['columns']}")
    print()
    
    # You'll need to adjust these column names based on your actual dataset
    text_column = 'text'  # Change to actual column name in your CSV
    response_column = 'response'  # Change if exists
    
    print("\n🎯 INTENT DISTRIBUTION")
    print("-" * 60)
    intents = processor.extract_intents_from_data(text_column)
    for intent, count in sorted(intents.items(), key=lambda x: x[1], reverse=True):
        print(f"{intent:20} {count:5} occurrences")
    print()
    
    print("\n❓ COMMON QUESTIONS")
    print("-" * 60)
    questions = processor.extract_common_questions(text_column, top_n=10)
    for i, q in enumerate(questions[:10], 1):
        print(f"{i}. {q[:80]}...")
    print()
    
    print("\n💭 SENTIMENT DISTRIBUTION")
    print("-" * 60)
    sentiments = processor.analyze_sentiment_distribution(text_column)
    for sentiment, count in sentiments.items():
        print(f"{sentiment.capitalize():15} {count:5} messages")
    print()
    
    print("\n📝 GENERATING FAQs")
    print("-" * 60)
    faqs = processor.generate_training_faqs(text_column, response_column, limit=30)
    print(f"Generated {len(faqs)} FAQ entries")
    
    # Save to file
    processor.save_faqs_to_json(faqs, 'data/kaggle_faqs.json')
    
    # Merge with existing FAQs
    print("\n🔗 MERGING WITH EXISTING FAQs")
    print("-" * 60)
    merged_faqs = processor.merge_with_existing_faqs('data/faqs.json', faqs)
    
    # Save merged FAQs
    with open('data/faqs_combined.json', 'w') as f:
        json.dump({'faqs': merged_faqs}, f, indent=2)
    
    print(f"✅ Saved {len(merged_faqs)} combined FAQs to data/faqs_combined.json")
    print()
    
    print("=" * 60)
    print("✅ PROCESSING COMPLETE!")
    print("=" * 60)
    print("\n💡 Next steps:")
    print("1. Review data/kaggle_faqs.json")
    print("2. Update src/chatbot.py to use data/faqs_combined.json")
    print("3. Test chatbot with new FAQs")
    print()

if __name__ == "__main__":
    main()
