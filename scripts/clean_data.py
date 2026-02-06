
"""
DYNAMIC DATA CLEANING SCRIPT
Automatically detects and cleans ALL CSV files in data/raw/

Handles any number of stocks - no manual updates needed!
"""

import pandas as pd
import numpy as np
import os
from datetime import datetime

class DynamicDataCleaner:
    """
    Cleans ALL stock data files found in raw folder
    """
    
    def __init__(self, input_folder='data/raw', output_folder='data/cleaned'):
        self.input_folder = input_folder
        self.output_folder = output_folder
        os.makedirs(output_folder, exist_ok=True)
    
    def get_all_stock_files(self):
        """
        Automatically find all *_raw.csv files
        
        Returns:
            dict: {symbol: filepath}
        """
        
        stock_files = {}
        
        if not os.path.exists(self.input_folder):
            print(f"❌ Folder not found: {self.input_folder}")
            return stock_files
        
        # List all files
        all_files = os.listdir(self.input_folder)
        
        # Filter for *_raw.csv
        for filename in all_files:
            if filename.endswith('_raw.csv'):
                symbol = filename.replace('_raw.csv', '').upper()
                filepath = os.path.join(self.input_folder, filename)
                stock_files[symbol] = filepath
        
        return stock_files
    
    def clean_single_stock(self, filepath, stock_symbol):
        """
        Clean data for one stock
        """
        
        print(f"\n{'='*70}")
        print(f"Processing: {stock_symbol}")
        print(f"{'='*70}")
        
        # Load data
        print("Step 1: Loading data...", end=" ")
        try:
            df = pd.read_csv(filepath)
            print(f"✓ Loaded {len(df)} rows")
        except Exception as e:
            print(f"❌ Error: {e}")
            return None
        
        # Select required columns
        required_cols = ['Date', 'Open', 'High', 'Low', 'Close', 'Volume']
        df = df[required_cols].copy()
        
        # Add symbol
        df['Symbol'] = stock_symbol
        
        # Convert date
        print("Step 2: Converting dates...", end=" ")
        df['Date'] = pd.to_datetime(df['Date'], errors='coerce')
        print("✓")
        
        # Convert numeric columns
        print("Step 3: Converting numbers...", end=" ")
        for col in ['Open', 'High', 'Low', 'Close', 'Volume']:
            df[col] = pd.to_numeric(df[col], errors='coerce')
        print("✓")
        
        # Remove missing values
        print("Step 4: Cleaning data...", end=" ")
        before = len(df)
        df = df.dropna(subset=['Date', 'Open', 'High', 'Low', 'Close'])
        after = len(df)
        print(f"✓ Removed {before - after} rows with missing data")
        
        # Remove invalid prices
        print("Step 5: Removing invalid prices...", end=" ")
        before = len(df)
        df = df[(df['Close'] > 0) & (df['Open'] > 0) & 
                (df['High'] > 0) & (df['Low'] > 0)]
        after = len(df)
        print(f"✓ Removed {before - after} invalid rows")
        
        # Check logical consistency
        print("Step 6: Checking price consistency...", end=" ")
        before = len(df)
        df = df[(df['High'] >= df['Low']) & 
                (df['High'] >= df['Open']) & 
                (df['High'] >= df['Close']) &
                (df['Low'] <= df['Open']) & 
                (df['Low'] <= df['Close'])]
        after = len(df)
        print(f"✓ Removed {before - after} inconsistent rows")
        
        # Sort by date (oldest first)
        print("Step 7: Sorting by date...", end=" ")
        df = df.sort_values('Date')
        df = df.reset_index(drop=True)
        print("✓")
        
        # Remove duplicates
        print("Step 8: Removing duplicates...", end=" ")
        before = len(df)
        df = df.drop_duplicates(subset=['Date'], keep='first')
        after = len(df)
        print(f"✓ Removed {before - after} duplicates")
        
        print(f"\n✓ Basic cleaning complete: {len(df)} rows remaining")
        return df
    
    def add_features(self, df, stock_symbol):
        """
        Add ML features
        """
        
        print(f"\n{'='*70}")
        print(f"Adding Features: {stock_symbol}")
        print(f"{'='*70}")
        
        df = df.copy()
        
        # Create target
        print("Step 1: Creating target variable...", end=" ")
        df['Tomorrow'] = df['Close'].shift(-1)
        df['Target'] = (df['Tomorrow'] > df['Close']).astype(int)
        print("✓")
        
        # Rolling features
        horizons = [2, 5, 20, 60, 250]
        
        print("Step 2: Calculating rolling features:")
        for horizon in horizons:
            print(f"   • {horizon}-day features...", end=" ")
            
            # Rolling average
            rolling_avg = df['Close'].rolling(horizon).mean()
            
            # Close ratio
            df[f'Close_Ratio_{horizon}'] = df['Close'] / rolling_avg
            
            # Trend
            df[f'Trend_{horizon}'] = df['Target'].shift(1).rolling(horizon).sum()
            
            print("✓")
        
        # Remove NaN
        print("Step 3: Removing NaN from features...", end=" ")
        before = len(df)
        df = df.dropna()
        after = len(df)
        print(f"✓ Removed {before - after} rows")
        
        print(f"\n✓ Features added: {len(df)} rows ready for ML")
        print(f"  Date range: {df['Date'].min().strftime('%Y-%m-%d')} to {df['Date'].max().strftime('%Y-%m-%d')}")
        
        return df
    
    def process_all_stocks(self):
        """
        Process ALL stocks found in raw folder
        """
        
        print("\n" + "="*70)
        print("DYNAMIC DATA CLEANING")
        print("="*70)
        
        # Automatically detect all stock files
        stock_files = self.get_all_stock_files()
        
        if not stock_files:
            print("\n❌ No *_raw.csv files found!")
            print(f"   Please add CSV files to: {self.input_folder}")
            return None
        
        print(f"\n✓ Found {len(stock_files)} stock files:")
        for symbol in stock_files.keys():
            print(f"   • {symbol}")
        
        print("\n" + "="*70)
        
        all_cleaned = []
        summary = []
        
        for i, (symbol, filepath) in enumerate(stock_files.items(), 1):
            print(f"\n[{i}/{len(stock_files)}] {symbol}")
            print("-" * 70)
            
            # Clean
            cleaned = self.clean_single_stock(filepath, symbol)
            
            if cleaned is None:
                summary.append({
                    'Symbol': symbol,
                    'Status': 'Failed',
                    'Rows': 0,
                    'Error': 'Cleaning failed'
                })
                continue
            
            # Add features
            featured = self.add_features(cleaned, symbol)
            
            # Save individual file
            output_file = os.path.join(self.output_folder, f'{symbol}_cleaned.csv')
            featured.to_csv(output_file, index=False)
            print(f"✓ Saved: {output_file}")
            
            all_cleaned.append(featured)
            
            summary.append({
                'Symbol': symbol,
                'Status': 'Success',
                'Rows': len(featured),
                'Date_From': featured['Date'].min().strftime('%Y-%m-%d'),
                'Date_To': featured['Date'].max().strftime('%Y-%m-%d')
            })
        
        # Combine all stocks
        if all_cleaned:
            combined = pd.concat(all_cleaned, ignore_index=True)
            combined_file = os.path.join(self.output_folder, 'all_stocks_cleaned.csv')
            combined.to_csv(combined_file, index=False)
            
            print(f"\n{'='*70}")
            print("CLEANING COMPLETE!")
            print(f"{'='*70}")
            print(f"\nCombined file: {combined_file}")
            print(f"Total rows: {len(combined):,}")
            
            # Display summary
            summary_df = pd.DataFrame(summary)
            print(f"\n{'='*70}")
            print("SUMMARY BY STOCK")
            print(f"{'='*70}\n")
            print(summary_df.to_string(index=False))
            
            # Save summary
            summary_file = os.path.join(self.output_folder, '_cleaning_summary.csv')
            summary_df.to_csv(summary_file, index=False)
            print(f"\n✓ Summary saved: {summary_file}")
            
            # Statistics
            successful = len([s for s in summary if s['Status'] == 'Success'])
            total_rows = sum([s['Rows'] for s in summary if s['Status'] == 'Success'])
            
            print(f"\n{'='*70}")
            print("STATISTICS")
            print(f"{'='*70}")
            print(f"  Successfully processed: {successful}/{len(stock_files)} stocks")
            print(f"  Total data points: {total_rows:,}")
            print(f"  Average per stock: {total_rows//successful if successful > 0 else 0:,} rows")
            
            if successful == len(stock_files):
                print(f"\n  🎉 ALL STOCKS CLEANED SUCCESSFULLY!")
                print(f"\n  ✅ Ready for ML training!")
            
            return combined
        else:
            print(f"\n❌ No stocks were successfully cleaned")
            return None


def main():
    """
    Main function
    """
    
    print("\n" + "="*70)
    print("DYNAMIC DATA CLEANING SCRIPT")
    print("="*70)
    print("\nThis script automatically finds and cleans ALL")
    print("*_raw.csv files in the data/raw/ folder.")
    print("\nNo need to manually add stock names!")
    print("\nEstimated time: 2-5 minutes")
    
    input("\nPress ENTER to start cleaning...")
    
    cleaner = DynamicDataCleaner(
        input_folder='data/raw',
        output_folder='data/cleaned'
    )
    
    result = cleaner.process_all_stocks()
    
    if result is not None:
        print("\n" + "="*70)
        print("✅ DATA CLEANING COMPLETE!")
        print("="*70)
        print("\nYour cleaned data is in: data/cleaned/")
        print("\nFiles created:")
        print("  • Individual: [STOCK]_cleaned.csv")
        print("  • Combined: all_stocks_cleaned.csv")
        print("  • Summary: _cleaning_summary.csv")
        print("\n" + "="*70)
        print("NEXT STEP: Train ML Models")
        print("="*70)
        print("\nRun: python train_models.py")
    else:
        print("\n" + "="*70)
        print("❌ CLEANING FAILED")
        print("="*70)
        print("\nPlease check the errors above and fix your data.")


if __name__ == "__main__":
    main()