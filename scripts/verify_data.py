"""
DYNAMIC DATA VERIFICATION SCRIPT
Automatically detects and verifies ALL CSV files in data/raw/

No need to manually add stock names!
"""

import pandas as pd
import os
from datetime import datetime

def get_all_stock_files(data_folder='data/raw'):
    """
    Automatically find all *_raw.csv files in the folder
    
    Returns:
        dict: {symbol: filepath}
    """
    
    stock_files = {}
    
    if not os.path.exists(data_folder):
        print(f"❌ Folder not found: {data_folder}")
        return stock_files
    
    # List all files in the folder
    all_files = os.listdir(data_folder)
    
    # Filter for *_raw.csv files
    for filename in all_files:
        if filename.endswith('_raw.csv'):
            # Extract symbol from filename
            # e.g., "NABIL_raw.csv" → "NABIL"
            symbol = filename.replace('_raw.csv', '').upper()
            filepath = os.path.join(data_folder, filename)
            stock_files[symbol] = filepath
    
    return stock_files


def verify_csv_file(filepath, symbol):
    """
    Verify a single CSV file
    """
    
    print(f"\n{'='*70}")
    print(f"Checking: {symbol}")
    print(f"{'='*70}")
    
    issues = []
    warnings = []
    
    # Check file exists
    if not os.path.exists(filepath):
        print(f"❌ FILE NOT FOUND: {filepath}")
        return False
    
    print(f"✓ File exists: {filepath}")
    
    try:
        # Try to read the file
        df = pd.read_csv(filepath)
        print(f"✓ File readable: {len(df)} rows")
        
        # Check columns
        required_cols = ['Date', 'Open', 'High', 'Low', 'Close', 'Volume', 'Symbol']
        actual_cols = df.columns.tolist()
        
        print(f"\nColumns found: {actual_cols}")
        
        missing_cols = [col for col in required_cols if col not in actual_cols]
        extra_cols = [col for col in actual_cols if col not in required_cols]
        
        if missing_cols:
            issues.append(f"Missing columns: {missing_cols}")
            print(f"❌ Missing: {missing_cols}")
        else:
            print(f"✓ All required columns present")
        
        if extra_cols:
            warnings.append(f"Extra columns (will be ignored): {extra_cols}")
            print(f"⚠️  Extra columns: {extra_cols}")
        
        # Check for required columns only
        if not missing_cols:
            # Check date format
            try:
                df['Date'] = pd.to_datetime(df['Date'], errors='coerce')
                null_dates = df['Date'].isnull().sum()
                
                if null_dates > 0:
                    issues.append(f"{null_dates} rows have invalid dates")
                    print(f"❌ {null_dates} invalid dates")
                else:
                    print(f"✓ All dates valid")
                    print(f"  Date range: {df['Date'].min()} to {df['Date'].max()}")
            except Exception as e:
                issues.append(f"Date column error: {e}")
                print(f"❌ Date format issue: {e}")
            
            # Check numeric columns
            numeric_cols = ['Open', 'High', 'Low', 'Close', 'Volume']
            for col in numeric_cols:
                try:
                    df[col] = pd.to_numeric(df[col], errors='coerce')
                    null_count = df[col].isnull().sum()
                    
                    if null_count > 0:
                        warnings.append(f"{col}: {null_count} missing values")
                        print(f"⚠️  {col}: {null_count} missing values")
                    else:
                        print(f"✓ {col}: All values numeric")
                except Exception as e:
                    issues.append(f"{col} not numeric: {e}")
                    print(f"❌ {col} error: {e}")
            
            # Check data quality
            if 'Close' in df.columns and 'Volume' in df.columns:
                avg_price = df['Close'].mean()
                avg_volume = df['Volume'].mean()
                
                print(f"\nData Quality:")
                print(f"  Average price: Rs. {avg_price:.2f}")
                print(f"  Average volume: {avg_volume:.0f}")
                
                if avg_price < 10:
                    warnings.append("Average price unusually low")
                    print(f"⚠️  Price seems low")
                
                if avg_volume < 100:
                    warnings.append("Average volume unusually low (illiquid)")
                    print(f"⚠️  Volume very low")
            
            # Check Symbol column
            if 'Symbol' in df.columns:
                unique_symbols = df['Symbol'].unique()
                
                if len(unique_symbols) > 1:
                    issues.append(f"Multiple symbols in file: {unique_symbols}")
                    print(f"❌ Multiple symbols: {unique_symbols}")
                elif len(unique_symbols) == 1:
                    if unique_symbols[0] != symbol:
                        warnings.append(f"Symbol mismatch: file has {unique_symbols[0]}, expected {symbol}")
                        print(f"⚠️  Symbol is {unique_symbols[0]}, expected {symbol}")
                    else:
                        print(f"✓ Symbol column correct: {symbol}")
            
            # Data sufficiency check
            if len(df) < 500:
                warnings.append(f"Only {len(df)} rows - minimum 500 recommended")
                print(f"⚠️  Only {len(df)} rows (need 500+ for good ML)")
            elif len(df) < 1000:
                warnings.append(f"Only {len(df)} rows - 1000+ recommended")
                print(f"⚠️  {len(df)} rows (1000+ recommended)")
            else:
                print(f"✓ Sufficient data: {len(df)} rows")
        
        # Summary
        print(f"\n{'='*70}")
        if issues:
            print(f"❌ ISSUES FOUND ({len(issues)}):")
            for issue in issues:
                print(f"   • {issue}")
            print(f"\n   ACTION REQUIRED: Fix these issues before cleaning")
            return False
        elif warnings:
            print(f"⚠️  WARNINGS ({len(warnings)}):")
            for warning in warnings:
                print(f"   • {warning}")
            print(f"\n   File is usable but may need attention")
            return True
        else:
            print(f"✅ PERFECT! No issues found")
            return True
    
    except Exception as e:
        print(f"❌ ERROR reading file: {e}")
        return False


def verify_all_files(data_folder='data/raw'):
    """
    Automatically verify ALL stock files in the folder
    """
    
    print("\n" + "="*70)
    print("DYNAMIC DATA VERIFICATION")
    print("="*70)
    print(f"\nScanning folder: {data_folder}")
    
    # Automatically detect all stock files
    stock_files = get_all_stock_files(data_folder)
    
    if not stock_files:
        print("\n❌ No *_raw.csv files found in the folder!")
        print(f"   Please add CSV files to: {data_folder}")
        return False
    
    print(f"\n✓ Found {len(stock_files)} stock files:")
    for symbol in stock_files.keys():
        print(f"   • {symbol}")
    
    print("\n" + "="*70)
    
    results = {}
    
    for symbol, filepath in stock_files.items():
        results[symbol] = verify_csv_file(filepath, symbol)
    
    # Summary
    print("\n" + "="*70)
    print("VERIFICATION SUMMARY")
    print("="*70)
    
    passed = sum(1 for v in results.values() if v)
    failed = len(results) - passed
    
    print(f"\nResults:")
    print(f"  ✅ Passed: {passed}/{len(results)} stocks")
    print(f"  ❌ Failed: {failed}/{len(results)} stocks")
    
    if failed > 0:
        print(f"\n⚠️  FAILED STOCKS:")
        for stock, status in results.items():
            if not status:
                print(f"   • {stock}")
        
        print(f"\n📝 ACTION REQUIRED:")
        print(f"   1. Fix the failed stock files")
        print(f"   2. Re-run this verification script")
        print(f"   3. Once all pass, run the cleaning script")
    else:
        print(f"\n🎉 ALL FILES VERIFIED!")
        print(f"   Ready to run cleaning script")
    
    return failed == 0


def main():
    """
    Main function
    """
    
    print("\n" + "="*70)
    print("DYNAMIC CSV DATA VERIFICATION TOOL")
    print("="*70)
    print("\nThis script automatically finds and verifies ALL")
    print("*_raw.csv files in the data/raw/ folder.")
    print("\nNo need to manually add stock names!\n")
    
    input("Press ENTER to start verification...")
    
    all_good = verify_all_files()
    
    if all_good:
        print("\n" + "="*70)
        print("✅ ALL CHECKS PASSED!")
        print("="*70)
        print("\nYour data is ready for cleaning.")
        print("\nNext step: Run the cleaning script")
        print("   python clean_data.py")
    else:
        print("\n" + "="*70)
        print("⚠️  SOME FILES NEED FIXING")
        print("="*70)
        print("\nPlease fix the issues above and run this script again.")


if __name__ == "__main__":
    main()