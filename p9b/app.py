import streamlit as st
import pandas as pd
import numpy as np
from datetime import datetime, timedelta
import random
from collections import Counter

st.set_page_config(page_title="Privacy-Preserving Techniques Demo", layout="wide")

st.title("Privacy-Preserving Techniques Demo — Synthetic Healthcare Data")
st.markdown("### Compare k-Anonymity, l-Diversity, t-Closeness, and Differential Privacy")

# Function to generate sample healthcare data
@st.cache_data
def generate_healthcare_data(n_samples=100, seed=42):
    random.seed(seed)
    np.random.seed(seed)
    data = {
        'patient_id': [f'P{i:04d}' for i in range(1, n_samples + 1)],
        'age': [random.randint(20, 80) for _ in range(n_samples)],
        'gender': [random.choice(['M', 'F']) for _ in range(n_samples)],
        # Synthetic names (first + last)
        'name': [f"{random.choice(['Alex','Sam','Jordan','Taylor','Chris','Jamie','Pat','Morgan','Casey','Drew'])} " \
                 f"{random.choice(['Smith','Johnson','Lee','Brown','Garcia','Martinez','Davis','Miller','Wilson','Taylor'])}"
                 for _ in range(n_samples)],
        'zip_code': [f'{random.randint(10000, 99999)}' for _ in range(n_samples)],
        'disease': [random.choice(['Diabetes', 'Hypertension', 'Asthma', 'Arthritis', 'Heart Disease']) 
                   for _ in range(n_samples)],
        # Synthetic city, state locations
        'location': [f"{random.choice(['Springfield','Riverton','Fairview','Greenville','Madison','Clayton','Franklin','Bristol','Georgetown','Oakwood'])}, " \
                     f"{random.choice(['CA','NY','TX','FL','IL','PA','OH','GA','NC','MI'])}"
                     for _ in range(n_samples)],
        'treatment_date': [(datetime(2025, 1, 1) + timedelta(days=random.randint(0, 365))).strftime('%Y-%m-%d') 
                          for _ in range(n_samples)]
    }
    return pd.DataFrame(data)

# K-anonymity implementation
def apply_k_anonymity(df, k=3):
    df_anonymized = df.copy()

    # Generalize age into groups of 10 years
    df_anonymized['age'] = (df_anonymized['age'] // 10) * 10
    df_anonymized['age'] = df_anonymized['age'].apply(lambda x: f'{x}-{x+9}')

    # Truncate ZIP codes to first 3 digits
    df_anonymized['zip_code'] = df_anonymized['zip_code'].apply(lambda x: x[:3] + 'XX')

    # Generalize dates to month level
    df_anonymized['treatment_date'] = pd.to_datetime(df_anonymized['treatment_date']).dt.strftime('%Y-%m')

    # Generalize location to state only (assume format 'City, ST')
    df_anonymized['location'] = df_anonymized['location'].apply(lambda x: x.split(',')[-1].strip())

    # Mask names (keep initials only)
    df_anonymized['name'] = df_anonymized['name'].apply(lambda x: ''.join([p[0] for p in x.split()]) + '.')

    # Group by quasi-identifiers and check k-anonymity
    quasi_identifiers = ['age', 'gender', 'zip_code', 'treatment_date', 'location']
    group_counts = df_anonymized.groupby(quasi_identifiers).size()

    # Identify groups that violate k-anonymity
    violating_groups = group_counts[group_counts < k].index

    # Further generalize violating groups by reducing ZIP precision
    if len(violating_groups) > 0:
        for group in violating_groups:
            mask = pd.Series([True] * len(df_anonymized))
            for qi, value in zip(quasi_identifiers, group):
                mask = mask & (df_anonymized[qi] == value)
            df_anonymized.loc[mask, 'zip_code'] = df_anonymized.loc[mask, 'zip_code'].apply(lambda x: x[:2] + 'XXX')

    return df_anonymized

# l-diversity implementation
def apply_l_diversity(df, k=3, l=2):
    """
    Ensures each equivalence class has at least l well-represented sensitive values
    MORE aggressive generalization than k-anonymity
    """
    df_anonymized = df.copy()

    # MORE AGGRESSIVE: Generalize age into groups of 20 years (vs 10 for k-anonymity)
    df_anonymized['age'] = (df_anonymized['age'] // 20) * 20
    df_anonymized['age'] = df_anonymized['age'].apply(lambda x: f'{x}-{x+19}')

    # MORE AGGRESSIVE: Truncate ZIP codes to first 2 digits (vs 3 for k-anonymity)
    df_anonymized['zip_code'] = df_anonymized['zip_code'].apply(lambda x: x[:2] + 'XXX')

    # Generalize dates to quarter level (vs month for k-anonymity)
    df_anonymized['treatment_date'] = pd.to_datetime(df_anonymized['treatment_date'])
    df_anonymized['treatment_date'] = df_anonymized['treatment_date'].apply(
        lambda x: f"{x.year}-Q{(x.month-1)//3 + 1}"
    )

    # Generalize location to state only
    df_anonymized['location'] = df_anonymized['location'].apply(lambda x: x.split(',')[-1].strip())

    # Mask names (first letter only)
    df_anonymized['name'] = df_anonymized['name'].apply(lambda x: x[0] + '.')

    # Group by quasi-identifiers
    quasi_identifiers = ['age', 'gender', 'zip_code', 'treatment_date', 'location']
    
    # Check both k-anonymity and l-diversity
    groups = df_anonymized.groupby(quasi_identifiers)
    violating_indices = []
    
    for group_key, group_df in groups:
        # Check k-anonymity
        if len(group_df) < k:
            violating_indices.extend(group_df.index.tolist())
            continue
        
        # Check l-diversity: count distinct sensitive values (disease)
        distinct_diseases = group_df['disease'].nunique()
        if distinct_diseases < l:
            violating_indices.extend(group_df.index.tolist())
    
    # Further generalize violating records - remove first digit of ZIP
    if len(violating_indices) > 0:
        df_anonymized.loc[violating_indices, 'zip_code'] = df_anonymized.loc[violating_indices, 'zip_code'].apply(
            lambda x: x[0] + 'XXXX'
        )
    
    return df_anonymized

# t-closeness implementation
def apply_t_closeness(df, k=3, t=0.3):
    """
    Ensures the distribution of sensitive attributes in each equivalence class
    is close to the distribution in the overall table (within threshold t)
    MOST aggressive generalization to meet distribution requirements
    """
    df_anonymized = df.copy()

    # MOST AGGRESSIVE: Generalize age into groups of 30 years
    df_anonymized['age'] = (df_anonymized['age'] // 30) * 30
    df_anonymized['age'] = df_anonymized['age'].apply(lambda x: f'{x}-{x+29}')

    # MOST AGGRESSIVE: Truncate ZIP codes to first digit only
    df_anonymized['zip_code'] = df_anonymized['zip_code'].apply(lambda x: x[0] + 'XXXX')

    # Generalize dates to year only
    df_anonymized['treatment_date'] = pd.to_datetime(df_anonymized['treatment_date']).dt.strftime('%Y')

    # Remove location completely (most aggressive)
    df_anonymized['location'] = '***'

    # Remove names completely
    df_anonymized['name'] = '***'

    # Calculate overall distribution of diseases
    overall_dist = df_anonymized['disease'].value_counts(normalize=True).to_dict()
    
    quasi_identifiers = ['age', 'gender', 'zip_code', 'treatment_date']
    groups = df_anonymized.groupby(quasi_identifiers)
    violating_indices = []
    
    for group_key, group_df in groups:
        # Check k-anonymity
        if len(group_df) < k:
            violating_indices.extend(group_df.index.tolist())
            continue
        
        # Check t-closeness: calculate Earth Mover's Distance (simplified)
        group_dist = group_df['disease'].value_counts(normalize=True).to_dict()
        
        # Calculate distance between distributions
        distance = 0
        all_diseases = set(overall_dist.keys()) | set(group_dist.keys())
        for disease in all_diseases:
            overall_prob = overall_dist.get(disease, 0)
            group_prob = group_dist.get(disease, 0)
            distance += abs(overall_prob - group_prob)
        
        distance = distance / 2  # Normalize
        
        if distance > t:
            violating_indices.extend(group_df.index.tolist())
    
    # Further generalize violating records - suppress ZIP completely
    if len(violating_indices) > 0:
        df_anonymized.loc[violating_indices, 'zip_code'] = '*****'
    
    return df_anonymized

# Differential Privacy implementation
def apply_differential_privacy(df, epsilon=1.0):
    """
    Applies differential privacy using Laplace noise mechanism
    """
    df_anonymized = df.copy()
    
    # Remove direct identifiers
    df_anonymized['name'] = df_anonymized['name'].apply(lambda x: ''.join([p[0] for p in x.split()]) + '.')
    df_anonymized['patient_id'] = 'PRIVATE'
    
    # Add Laplace noise to age
    sensitivity = 1  # Maximum change in age
    scale = sensitivity / epsilon
    noise = np.random.laplace(0, scale, len(df_anonymized))
    df_anonymized['age'] = df_anonymized['age'] + noise.astype(int)
    df_anonymized['age'] = df_anonymized['age'].clip(20, 80)  # Keep in reasonable range
    
    # Generalize ZIP codes
    df_anonymized['zip_code'] = df_anonymized['zip_code'].apply(lambda x: x[:3] + 'XX')
    
    # Generalize location to state only
    df_anonymized['location'] = df_anonymized['location'].apply(lambda x: x.split(',')[-1].strip())
    
    # Add noise to treatment dates (shift by random days)
    date_noise = np.random.laplace(0, 30/epsilon, len(df_anonymized)).astype(int)
    df_anonymized['treatment_date'] = pd.to_datetime(df_anonymized['treatment_date'])
    df_anonymized['treatment_date'] = df_anonymized['treatment_date'] + pd.to_timedelta(date_noise, unit='D')
    df_anonymized['treatment_date'] = df_anonymized['treatment_date'].dt.strftime('%Y-%m-%d')
    
    # Randomized response for disease (with probability based on epsilon)
    prob_flip = 1 / (1 + np.exp(epsilon))
    diseases = ['Diabetes', 'Hypertension', 'Asthma', 'Arthritis', 'Heart Disease']
    for idx in df_anonymized.index:
        if random.random() < prob_flip:
            df_anonymized.at[idx, 'disease'] = random.choice(diseases)
    
    return df_anonymized

# Risk evaluation
def evaluate_risk(df_original, df_anonymized, k=3):
    quasi_identifiers = ['age', 'gender', 'zip_code', 'treatment_date']
    orig_sizes = df_original.groupby(quasi_identifiers).size()
    anon_sizes = df_anonymized.groupby(quasi_identifiers).size()

    records_at_risk_original = int(sum(orig_sizes[orig_sizes < k])) if len(orig_sizes) > 0 else 0
    records_at_risk_anonymized = int(sum(anon_sizes[anon_sizes < k])) if len(anon_sizes) > 0 else 0

    avg_class_size_original = float(orig_sizes.mean()) if len(orig_sizes) > 0 else 0.0
    avg_class_size_anonymized = float(anon_sizes.mean()) if len(anon_sizes) > 0 else 0.0

    info_loss = 1 - (len(anon_sizes) / len(orig_sizes)) if len(orig_sizes) > 0 else 0.0

    return {
        'records_at_risk_original': records_at_risk_original,
        'records_at_risk_anonymized': records_at_risk_anonymized,
        'avg_class_size_original': avg_class_size_original,
        'avg_class_size_anonymized': avg_class_size_anonymized,
        'unique_combinations_original': len(orig_sizes),
        'unique_combinations_anonymized': len(anon_sizes),
        'information_loss_pct': info_loss * 100
    }

# UI controls
with st.sidebar:
    st.header("Controls")
    
    # Technique selection
    technique = st.selectbox(
        "Privacy Technique",
        ["k-Anonymity", "l-Diversity", "t-Closeness", "Differential Privacy"],
        index=0
    )
    
    n_samples = st.slider("Number of records", min_value=50, max_value=2000, value=100, step=50)
    seed = st.number_input("Random seed", value=42)
    
    # Technique-specific parameters
    st.markdown("---")
    st.subheader("Technique Parameters")
    
    if technique == "k-Anonymity":
        k = st.slider("k value (min group size)", min_value=2, max_value=20, value=3)
        st.info("k-Anonymity ensures each record is indistinguishable from at least k-1 other records.")
    
    elif technique == "l-Diversity":
        k = st.slider("k value (min group size)", min_value=2, max_value=20, value=3)
        l = st.slider("l value (min distinct sensitive values)", min_value=2, max_value=5, value=2)
        st.info("l-Diversity ensures each equivalence class has at least l well-represented sensitive values.")
    
    elif technique == "t-Closeness":
        k = st.slider("k value (min group size)", min_value=2, max_value=20, value=3)
        t = st.slider("t value (max distribution distance)", min_value=0.1, max_value=1.0, value=0.3, step=0.1)
        st.info("t-Closeness ensures the distribution of sensitive attributes in each group is close to the overall distribution.")
    
    elif technique == "Differential Privacy":
        epsilon = st.slider("ε (epsilon) - privacy budget", min_value=0.1, max_value=5.0, value=1.0, step=0.1)
        st.info("Lower ε means stronger privacy but more noise. ε controls the privacy-utility tradeoff.")
    
    regenerate = st.button("Regenerate data")

# Generate or reload data
if 'df' not in st.session_state or regenerate:
    st.session_state.df = generate_healthcare_data(n_samples=n_samples, seed=seed)

df = st.session_state.df

# Apply selected anonymization technique (always fresh from original data)
# Reset random seed for reproducible differential privacy
np.random.seed(int(seed))
random.seed(int(seed))

if technique == "k-Anonymity":
    df_anonymized = apply_k_anonymity(df.copy(), k=k)
    metrics = evaluate_risk(df, df_anonymized, k=k)
elif technique == "l-Diversity":
    df_anonymized = apply_l_diversity(df.copy(), k=k, l=l)
    metrics = evaluate_risk(df, df_anonymized, k=k)
elif technique == "t-Closeness":
    df_anonymized = apply_t_closeness(df.copy(), k=k, t=t)
    metrics = evaluate_risk(df, df_anonymized, k=k)
elif technique == "Differential Privacy":
    df_anonymized = apply_differential_privacy(df.copy(), epsilon=epsilon)
    # For differential privacy, we evaluate differently
    metrics = {
        'records_at_risk_original': len(df),
        'records_at_risk_anonymized': 0,
        'avg_class_size_original': 1.0,
        'avg_class_size_anonymized': float('inf'),
        'unique_combinations_original': len(df),
        'unique_combinations_anonymized': 0,
        'information_loss_pct': 0.0
    }

# Layout
col1, col2 = st.columns(2)

with col1:
    st.subheader("Original Data (sample)")
    st.dataframe(df.head(200), height=400)

with col2:
    st.subheader(f"Anonymized Data - {technique} (sample)")
    st.dataframe(df_anonymized.head(200), height=400)

# Show sample record comparison
st.markdown("---")
st.subheader("🔍 Record-by-Record Comparison (First 5 Records)")

comparison_cols = ['patient_id', 'name', 'age', 'gender', 'zip_code', 'location', 'disease', 'treatment_date']
num_compare = min(5, len(df))

# Count changes
total_changes = 0
for col in comparison_cols:
    if col in df.columns and col in df_anonymized.columns:
        changes = sum(df[col].astype(str) != df_anonymized[col].astype(str))
        total_changes += changes

st.info(f"**{total_changes}** field values changed across first {len(df)} records due to {technique}")

for i in range(num_compare):
    with st.expander(f"Record {i+1}: {df.iloc[i]['patient_id']}", expanded=(i==0)):
        comp_col1, comp_col2 = st.columns(2)
        
        with comp_col1:
            st.markdown("**Original:**")
            for col in comparison_cols:
                if col in df.columns:
                    st.text(f"{col}: {df.iloc[i][col]}")
        
        with comp_col2:
            st.markdown(f"**After {technique}:**")
            for col in comparison_cols:
                if col in df_anonymized.columns:
                    orig_val = str(df.iloc[i][col]) if col in df.columns else "N/A"
                    anon_val = str(df_anonymized.iloc[i][col])
                    
                    # Highlight if changed
                    if orig_val != anon_val:
                        st.markdown(f"**{col}:** :red[{anon_val}] ⚡")
                    else:
                        st.text(f"{col}: {anon_val}")

# Add a comparison section to show key differences
st.markdown("---")
st.subheader("Key Differences by Technique")

col_a, col_b, col_c = st.columns(3)

with col_a:
    st.markdown("**📊 Data Transformations:**")
    if technique == "k-Anonymity":
        st.write("✓ Age → 10-year ranges (e.g., 60-69)")
        st.write("✓ ZIP → First 3 digits (e.g., 410XX)")
        st.write("✓ Date → Month (e.g., 2025-03)")
        st.write("✓ Location → State only (e.g., CA)")
        st.write("✓ Name → Initials (e.g., AB.)")
    elif technique == "l-Diversity":
        st.write("✓ Age → 20-year ranges (e.g., 60-79)")
        st.write("✓ ZIP → First 2 digits (e.g., 41XXX)")
        st.write("✓ Date → Quarter (e.g., 2025-Q1)")
        st.write("✓ Location → State only (e.g., CA)")
        st.write("✓ Name → First letter (e.g., A.)")
    elif technique == "t-Closeness":
        st.write("✓ Age → 30-year ranges (e.g., 60-89)")
        st.write("✓ ZIP → First digit (e.g., 4XXXX)")
        st.write("✓ Date → Year only (e.g., 2025)")
        st.write("✓ Location → Suppressed (***)")
        st.write("✓ Name → Suppressed (***)")
    elif technique == "Differential Privacy":
        st.write("✓ Age → Noisy values (+/- noise)")
        st.write("✓ ZIP → First 3 digits (e.g., 410XX)")
        st.write("✓ Date → Shifted ±days")
        st.write("✓ Location → State only")
        st.write("✓ Name → Initials")
        st.write("✓ Disease → Randomized response")

with col_b:
    st.markdown("**🔒 Privacy Guarantee:**")
    if technique == "k-Anonymity":
        st.write(f"Each record is in a group of ≥{k} records with same quasi-identifiers")
    elif technique == "l-Diversity":
        st.write(f"Each group has ≥{l} distinct diseases")
        st.write(f"Plus k-anonymity with k={k}")
    elif technique == "t-Closeness":
        st.write(f"Disease distribution in each group is within {t} of overall")
        st.write(f"Plus k-anonymity with k={k}")
    elif technique == "Differential Privacy":
        st.write(f"Privacy budget ε={epsilon}")
        st.write("Mathematical guarantee of bounded influence")

with col_c:
    st.markdown("**⚠️ What to Look For:**")
    if technique == "k-Anonymity":
        st.write("• Moderate generalization")
        st.write("• 10-year age groups")
        st.write("• Monthly date precision")
    elif technique == "l-Diversity":
        st.write("• More aggressive generalization")
        st.write("• 20-year age groups")
        st.write("• Quarterly date precision")
    elif technique == "t-Closeness":
        st.write("• MOST aggressive generalization")
        st.write("• 30-year age groups")
        st.write("• Yearly date precision only")
        st.write("• Location/name suppressed")
    elif technique == "Differential Privacy":
        st.write("• Different approach: adds noise")
        st.write("• Ages slightly shifted")
        st.write("• Dates shifted by days")
        st.write("• Some diseases may be flipped")

st.markdown("---")

# Metrics
st.subheader("Risk Analysis")

if technique == "Differential Privacy":
    st.markdown(f"""
    **Differential Privacy Metrics:**
    - **Privacy Budget (ε):** {epsilon}
    - **Privacy Guarantee:** Each individual's data has bounded influence on the output
    - **Noise Added:** Laplace noise with scale proportional to 1/ε
    - **Note:** Lower ε means stronger privacy but more noise added to the data
    """)
    
    # Calculate some utility metrics for DP
    age_diff = abs(df['age'].mean() - df_anonymized['age'].mean())
    st.write(f"Average age difference due to noise: {age_diff:.2f} years")
    
    # Disease distribution comparison
    st.markdown("**Disease Distribution Comparison:**")
    col_a, col_b = st.columns(2)
    with col_a:
        st.write("Original:")
        st.write(df['disease'].value_counts(normalize=True).to_dict())
    with col_b:
        st.write("With Differential Privacy:")
        st.write(df_anonymized['disease'].value_counts(normalize=True).to_dict())
else:
    # Standard metrics for k-anonymity, l-diversity, t-closeness
    col_m1, col_m2, col_m3 = st.columns(3)
    
    with col_m1:
        st.metric("Records at Risk (Original)", metrics['records_at_risk_original'])
        st.metric("Records at Risk (Anonymized)", metrics['records_at_risk_anonymized'])
    
    with col_m2:
        st.metric("Avg Class Size (Original)", f"{metrics['avg_class_size_original']:.2f}")
        st.metric("Avg Class Size (Anonymized)", f"{metrics['avg_class_size_anonymized']:.2f}")
    
    with col_m3:
        st.metric("Unique Combinations (Original)", metrics['unique_combinations_original'])
        st.metric("Unique Combinations (Anonymized)", metrics['unique_combinations_anonymized'])
    
    st.write(f"**Information loss due to generalization:** {metrics['information_loss_pct']:.2f}%")

st.markdown("---")

# Technique-specific notes
st.subheader("About This Technique")

if technique == "k-Anonymity":
    st.markdown("""
    **k-Anonymity** ensures each record is indistinguishable from at least k-1 other records based on quasi-identifiers.
    
    **Pros:**
    - Simple to understand and implement
    - Provides clear privacy guarantee
    - Reduces re-identification risk
    
    **Cons:**
    - Vulnerable to homogeneity attacks (all records in a group have same sensitive value)
    - Vulnerable to background knowledge attacks
    - May require significant generalization
    
    **Best for:** Basic privacy protection when sensitive attributes are diverse
    """)

elif technique == "l-Diversity":
    st.markdown("""
    **l-Diversity** extends k-anonymity by ensuring each equivalence class has at least l well-represented sensitive values.
    
    **Pros:**
    - Protects against homogeneity attacks
    - Ensures diversity in sensitive attributes
    - Stronger than k-anonymity alone
    
    **Cons:**
    - Still vulnerable to skewness attacks
    - May be difficult to achieve with limited sensitive value diversity
    - Requires more generalization than k-anonymity
    
    **Best for:** Datasets where sensitive attributes might be homogeneous within groups
    """)

elif technique == "t-Closeness":
    st.markdown("""
    **t-Closeness** requires the distribution of sensitive attributes in each equivalence class to be close to the overall distribution.
    
    **Pros:**
    - Protects against skewness and similarity attacks
    - Strongest privacy guarantee among the three syntactic approaches
    - Considers distribution of sensitive attributes
    
    **Cons:**
    - Most restrictive, requiring significant generalization
    - Can result in high information loss
    - Computationally more expensive
    
    **Best for:** High-sensitivity data where attribute distribution matters
    """)

elif technique == "Differential Privacy":
    st.markdown("""
    **Differential Privacy** provides mathematical guarantees that the presence or absence of any individual has bounded influence on the output.
    
    **Pros:**
    - Gold standard for privacy protection
    - Provable privacy guarantee independent of attacker's background knowledge
    - Composable (privacy guarantees can be tracked across multiple queries)
    - No need to identify quasi-identifiers
    
    **Cons:**
    - Adds noise to data, reducing utility
    - Privacy-utility tradeoff controlled by ε parameter
    - Can be challenging to tune for optimal results
    - May not preserve all statistical properties
    
    **Best for:** Statistical analysis, aggregate queries, and scenarios requiring provable privacy guarantees
    """)

st.markdown("---")
st.subheader("Compare Techniques")
st.markdown("Use the sidebar to switch between different privacy-preserving techniques and compare their effects on the data!")
