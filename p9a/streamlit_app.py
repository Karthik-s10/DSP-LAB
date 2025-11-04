import streamlit as st
import pandas as pd
import io
from src.data_processor import DataProcessor
from src.utils import mask_pii, hash_pii, hash_pii_full

def main():
    st.title("PII Data Classifier")
    st.write("Upload a CSV file to identify and classify PII data")

    # File upload
    uploaded_file = st.file_uploader("Choose a CSV file", type="csv")
    
    # Context selection
    data_context = st.selectbox(
        "Select the data context",
        ["Data stored in database (at-rest)", 
         "Data being transferred (in-transit)", 
         "Data being processed (in-use)"]
    )
    
    # Anonymization method selection
    st.subheader("Anonymization Settings")
    col1, col2 = st.columns(2)
    
    with col1:
        anonymization_method = st.radio(
            "Select anonymization method",
            ["Masking (Partial Redaction)", "Hashing (Cryptographic)"],
            help="Masking shows partial data (e.g., sara******son), Hashing converts data to irreversible hash"
        )
    
    with col2:
        if anonymization_method == "Hashing (Cryptographic)":
            hash_algorithm = st.selectbox(
                "Hash Algorithm",
                ["sha256", "sha512", "md5"],
                help="SHA-256 recommended for security, MD5 for compatibility"
            )
            show_full_hash = st.checkbox(
                "Show full hash", 
                value=False,
                help="Show complete hash instead of truncated version"
            )
        else:
            hash_algorithm = "sha256"
            show_full_hash = False

    if uploaded_file is not None:
        # Read the uploaded file
        df = pd.read_csv(uploaded_file)
        
        # Save the uploaded file temporarily
        temp_path = "temp_upload.csv"
        df.to_csv(temp_path, index=False)
        
        # Initialize processor
        processor = DataProcessor()
        
        # Process the file
        results = processor.process_file(
            file_path=temp_path,
            context=data_context
        )
        
        # Display summary
        st.header("Data Classification Summary")
        st.write(f"**Data Type:** {results['data_type'].value}")
        st.write(f"**Data State:** {results['data_state'].value}")
        st.write(f"**Total Records:** {results['total_records']}")
        
        # Display PII information
        st.header("PII Information")
        if results.get('pii_found'):
            for column_info in results['pii_found']:
                column = column_info['column']
                st.subheader(f"Column: {column}")
                
                # Create a table of original and anonymized values
                anonymized_data = []
                for value in df[column].head():
                    original = str(value)
                    if anonymization_method == "Hashing (Cryptographic)":
                        if show_full_hash:
                            anonymized = hash_pii_full(original, hash_algorithm)
                        else:
                            anonymized = hash_pii(original, hash_algorithm, truncate=16)
                    else:
                        anonymized = mask_pii(original)
                    
                    anonymized_data.append({
                        "Original Value": value,
                        "Anonymized Value": anonymized
                    })
                
                st.write("Sample of detected PII data (first 5 rows):")
                st.table(pd.DataFrame(anonymized_data))
                
                # Group PII types and count occurrences
                pii_summary = {}
                for pii_type in column_info['pii_types']:
                    pii_key = pii_type['type']
                    if pii_key not in pii_summary:
                        pii_summary[pii_key] = {
                            'count': 0,
                            'examples': []
                        }
                    pii_summary[pii_key]['count'] += 1
                    if len(pii_summary[pii_key]['examples']) < 3:  # Store up to 3 examples
                        pii_summary[pii_key]['examples'].append(pii_type['example'])
                
                st.write("**PII Types Detected:**")
                for pii_type, info in pii_summary.items():
                    with st.expander(f"📋 {pii_type} - {info['count']} instance(s) found"):
                        st.write(f"**Count:** {info['count']}")
                        st.write("**Sample values:**")
                        for example in info['examples']:
                            st.code(example, language=None)
                
                st.write("---")
        else:
            st.write("No PII data detected in the uploaded file.")
        
        # Option to download the anonymized dataset
        st.header("Download Anonymized Data")
        
        # Add info box explaining the methods
        if anonymization_method == "Hashing (Cryptographic)":
            st.info(f"""
            🔒 **Hashing Method ({hash_algorithm.upper()})**
            - Creates irreversible cryptographic hash of data
            - Same input always produces same hash (deterministic)
            - Useful for data matching and deduplication
            - Cannot be reversed to original value
            - {'Full hash' if show_full_hash else 'Truncated hash'} will be shown
            """)
        else:
            st.info("""
            🎭 **Masking Method**
            - Shows first and last 4 characters
            - Middle portion replaced with asterisks
            - Allows pattern recognition
            - Reversible if original data is known
            """)
        
        if st.button("Generate Anonymized Dataset"):
            # Create anonymized version of the entire dataset
            anonymized_df = df.copy()
            for column_info in results.get('pii_found', []):
                column = column_info['column']
                if anonymization_method == "Hashing (Cryptographic)":
                    if show_full_hash:
                        anonymized_df[column] = anonymized_df[column].apply(
                            lambda x: hash_pii_full(str(x), hash_algorithm)
                        )
                    else:
                        anonymized_df[column] = anonymized_df[column].apply(
                            lambda x: hash_pii(str(x), hash_algorithm, truncate=16)
                        )
                else:
                    anonymized_df[column] = anonymized_df[column].apply(
                        lambda x: mask_pii(str(x))
                    )
            
            # Convert to CSV for download
            csv = anonymized_df.to_csv(index=False)
            file_suffix = "hashed" if anonymization_method == "Hashing (Cryptographic)" else "masked"
            st.download_button(
                label=f"Download {file_suffix.title()} CSV",
                data=csv,
                file_name=f"{file_suffix}_data.csv",
                mime="text/csv"
            )
            
            # Show preview
            st.write("Preview of anonymized dataset (first 10 rows):")
            st.dataframe(anonymized_df.head(10))

if __name__ == "__main__":
    main()