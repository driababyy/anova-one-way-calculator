import streamlit as st
import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
from scipy import stats
from anova_calculator import OneWayANOVA

# Page configuration
st.set_page_config(
    page_title="One-Way ANOVA Calculator",
    page_icon="📊",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Custom CSS
st.markdown("""
    <style>
    .main {
        padding: 2rem;
    }
    .stTabs [data-baseweb="tab-list"] button [data-testid="stMarkdownContainer"] p {
        font-size: 1.1rem;
        font-weight: 600;
    }
    </style>
    """, unsafe_allow_html=True)

# Title and description
st.title("📊 One-Way ANOVA Calculator")
st.markdown("**Interactive Statistical Analysis Tool for Comparing Multiple Groups**")
st.divider()

# Initialize session state
if 'anova_obj' not in st.session_state:
    st.session_state.anova_obj = None
if 'data_entered' not in st.session_state:
    st.session_state.data_entered = False

# Sidebar for navigation
with st.sidebar:
    st.header("🎯 Navigation")
    page = st.radio(
        "Select a page:",
        ["📝 Data Entry", "📈 Analysis", "📊 Visualizations", "💾 Export", "ℹ️ About"]
    )

# PAGE 1: DATA ENTRY
if page == "📝 Data Entry":
    st.header("📝 Data Entry")
    st.write("Enter your data for groups you want to compare using ANOVA analysis.")
    
    col1, col2 = st.columns([2, 1])
    
    with col1:
        num_groups = st.number_input(
            "Number of groups to compare:",
            min_value=2,
            max_value=10,
            value=3,
            help="You need at least 2 groups for ANOVA analysis"
        )
    
    with col2:
        input_method = st.selectbox(
            "Input method:",
            ["Manual Entry", "CSV Upload", "Paste Data"]
        )
    
    st.divider()
    
    groups = []
    group_names = []
    
    if input_method == "Manual Entry":
        st.subheader("Enter Data for Each Group")
        
        cols = st.columns(num_groups)
        for i in range(num_groups):
            with cols[i]:
                st.write(f"**Group {i+1}**")
                
                group_name = st.text_input(
                    f"Group {i+1} name:",
                    value=f"Group {i+1}",
                    key=f"name_{i}"
                )
                group_names.append(group_name)
                
                data_input = st.text_area(
                    f"Data points (space or comma separated):",
                    height=150,
                    key=f"data_{i}",
                    placeholder="23.5 24.1 22.8 25.3\nor\n23.5, 24.1, 22.8, 25.3"
                )
                
                if data_input.strip():
                    try:
                        if ',' in data_input:
                            data = [float(x.strip()) for x in data_input.split(',')]
                        else:
                            data = [float(x.strip()) for x in data_input.split()]
                        groups.append(data)
                        st.success(f"✓ {len(data)} values")
                    except ValueError:
                        st.error("Invalid data format. Use numbers only.")
                        groups.append([])\n    \n    elif input_method == "CSV Upload":
        st.subheader("Upload CSV File")
        uploaded_file = st.file_uploader("Choose a CSV file", type="csv")
        
        if uploaded_file is not None:
            df = pd.read_csv(uploaded_file)
            st.write("**Preview:**")
            st.dataframe(df)
            
            columns = st.multiselect(
                "Select columns to analyze:",
                options=df.columns.tolist(),
                default=df.columns.tolist()[:num_groups]
            )
            
            for col in columns:
                data = df[col].dropna().astype(float).tolist()
                groups.append(data)
                group_names.append(col)
    
    elif input_method == "Paste Data":
        st.subheader("Paste Data (Tab or Space Separated)")
        
        pasted_data = st.text_area(
            "Paste your data (groups in columns, samples in rows):",
            height=300,
            placeholder="Group1_name\tGroup2_name\tGroup3_name\n23.5\t26.1\t21.2\n24.1\t27.2\t20.9\n22.8\t26.8\t21.5"
        )
        
        if pasted_data.strip():
            lines = pasted_data.strip().split('\n')
            headers = lines[0].split('\t')
            num_groups = len(headers)
            group_names = headers
            
            for _ in range(num_groups):
                groups.append([])
            
            try:
                for line in lines[1:]:
                    values = line.split('\t')
                    for i, val in enumerate(values):
                        if val.strip():
                            groups[i].append(float(val.strip()))
                st.success("✓ Data parsed successfully")
            except ValueError as e:
                st.error(f"Error parsing data: {e}")
    
    st.divider()
    
    # Summary
    col1, col2 = st.columns(2)
    with col1:
        st.subheader("📋 Data Summary")
        if groups and all(len(g) > 0 for g in groups):
            summary_data = {
                "Group": group_names[:len(groups)],
                "N": [len(g) for g in groups],
                "Mean": [np.mean(g) for g in groups],
                "Std Dev": [np.std(g, ddof=1) if len(g) > 1 else 0 for g in groups]
            }
            st.dataframe(pd.DataFrame(summary_data), use_container_width=True)
    
    with col2:
        st.subheader("💾 Action")
        if groups and all(len(g) > 0 for g in groups):
            if st.button("✓ Load Data for Analysis", use_container_width=True, type="primary"):
                try:
                    st.session_state.anova_obj = OneWayANOVA(groups, group_names[:len(groups)])\n                    st.session_state.data_entered = True
                    st.success("✓ Data loaded successfully!")
                    st.balloons()
                except Exception as e:
                    st.error(f"Error: {e}")
        else:
            st.warning("Please enter valid data for all groups")

# PAGE 2: ANALYSIS
elif page == "📈 Analysis":
    if not st.session_state.data_entered or st.session_state.anova_obj is None:
        st.warning("⚠️ Please enter data first on the Data Entry page")
    else:
        st.header("📈 ANOVA Analysis Results")
        anova = st.session_state.anova_obj
        
        # Significance level
        col1, col2 = st.columns([2, 1])
        with col1:
            alpha = st.slider(
                "Significance Level (α):",
                min_value=0.01,
                max_value=0.10,
                value=0.05,
                step=0.01,
                help="Typically 0.05 for 95% confidence"
            )
        
        # Perform analysis
        results = anova.perform_anova(alpha)
        
        st.divider()
        
        # ANOVA Table
        st.subheader("📊 ANOVA Table")
        SSB, SSW, SST = anova.calculate_sum_of_squares()
        df_between, df_within, df_total = anova.calculate_degrees_of_freedom()
        MSB, MSW = anova.calculate_mean_squares()
        f_stat = anova.calculate_f_statistic()
        p_value = anova.calculate_p_value()
        
        anova_table = pd.DataFrame({
            'Source': ['Between', 'Within', 'Total'],
            'SS': [SSB, SSW, SST],
            'df': [df_between, df_within, df_total],
            'MS': [MSB, MSW, ''],
            'F': [f_stat, '', ''],
            'p-value': [p_value, '', '']
        })
        
        st.dataframe(anova_table, use_container_width=True)
        
        st.divider()
        
        # Results
        col1, col2, col3, col4 = st.columns(4)
        
        with col1:
            st.metric("F-statistic", f"{f_stat:.4f}")
        
        with col2:
            st.metric("p-value", f"{p_value:.6f}")
        
        with col3:
            eta_sq, omega_sq = anova.calculate_effect_size()
            st.metric("Effect Size (η²)", f"{eta_sq:.4f}")
        
        with col4:
            st.metric("Effect Size (ω²)", f"{omega_sq:.4f}")
        
        st.divider()
        
        # Interpretation
        st.subheader("📝 Interpretation")
        
        col1, col2 = st.columns(2)
        
        with col1:
            st.write("**Statistical Significance:**")
            if results['significant']:
                st.success(f"✓ **REJECT NULL HYPOTHESIS** (p < {alpha})")
                st.write("Groups are **significantly different**")
            else:
                st.info(f"⚠️ **FAIL TO REJECT NULL HYPOTHESIS** (p ≥ {alpha})")
                st.write("No significant difference between groups")
        
        with col2:
            st.write("**Effect Size Interpretation:**")
            eta_sq, omega_sq = anova.calculate_effect_size()
            if eta_sq < 0.01:
                effect = "Small"
            elif eta_sq < 0.06:
                effect = "Small to Medium"
            elif eta_sq < 0.14:
                effect = "Medium to Large"
            else:
                effect = "Large"
            
            st.write(f"η² = {eta_sq:.4f} → **{effect} effect size**")
        
        st.divider()
        
        # Descriptive Statistics
        st.subheader("📋 Descriptive Statistics by Group")
        
        stats_dict = anova.get_descriptive_statistics()
        desc_df = pd.DataFrame({
            'Group': stats_dict.keys(),
            'N': [s['n'] for s in stats_dict.values()],
            'Mean': [f"{s['mean']:.4f}" for s in stats_dict.values()],
            'Std Dev': [f"{s['std']:.4f}" for s in stats_dict.values()],
            'Min': [f"{s['min']:.4f}" for s in stats_dict.values()],
            'Max': [f"{s['max']:.4f}" for s in stats_dict.values()],
            'Median': [f"{s['median']:.4f}" for s in stats_dict.values()]
        })
        
        st.dataframe(desc_df, use_container_width=True)

# PAGE 3: VISUALIZATIONS
elif page == "📊 Visualizations":
    if not st.session_state.data_entered or st.session_state.anova_obj is None:
        st.warning("⚠️ Please enter data first on the Data Entry page")
    else:
        st.header("📊 Visualizations")
        anova = st.session_state.anova_obj
        
        col1, col2 = st.columns(2)
        
        with col1:
            st.subheader("📦 Box Plot with Means")
            fig1 = anova.plot_groups(show_means=True)
            st.pyplot(fig1)
            plt.close(fig1)
        
        with col2:
            st.subheader("📈 Group Means with Error Bars")
            fig, ax = plt.subplots(figsize=(8, 5))
            
            x_pos = np.arange(len(anova.group_names))
            ax.bar(x_pos, anova.group_means, alpha=0.7, color='steelblue', 
                   yerr=anova.group_stds, capsize=5, error_kw={'linewidth': 2})
            ax.axhline(y=anova.grand_mean, color='r', linestyle='--', 
                      linewidth=2, label='Grand Mean')
            ax.set_xticks(x_pos)
            ax.set_xticklabels(anova.group_names)
            ax.set_ylabel('Mean Value', fontsize=11)
            ax.set_title('Group Means ± Std Dev', fontsize=12, fontweight='bold')
            ax.legend()
            ax.grid(True, alpha=0.3, axis='y')
            
            st.pyplot(fig)
            plt.close(fig)
        
        st.divider()
        
        col1, col2 = st.columns(2)
        
        with col1:
            st.subheader("📉 Standard Deviations")
            fig, ax = plt.subplots(figsize=(8, 5))
            
            x_pos = np.arange(len(anova.group_names))
            ax.bar(x_pos, anova.group_stds, alpha=0.7, color='coral')
            ax.set_xticks(x_pos)
            ax.set_xticklabels(anova.group_names)
            ax.set_ylabel('Std Dev', fontsize=11)
            ax.set_title('Standard Deviation by Group', fontsize=12, fontweight='bold')
            ax.grid(True, alpha=0.3, axis='y')
            
            st.pyplot(fig)
            plt.close(fig)
        
        with col2:
            st.subheader("🎲 F-Distribution")
            fig, ax = plt.subplots(figsize=(8, 5))
            
            f_stat = anova.calculate_f_statistic()
            p_value = anova.calculate_p_value()
            df_between, df_within, _ = anova.calculate_degrees_of_freedom()
            
            x = np.linspace(0, max(f_stat * 1.5, 5), 1000)
            y = stats.f.pdf(x, df_between, df_within)
            
            ax.plot(x, y, 'b-', linewidth=2)
            ax.axvline(f_stat, color='r', linestyle='--', linewidth=2, 
                      label=f'F-stat = {f_stat:.4f}')
            ax.fill_between(x[x >= f_stat], y[x >= f_stat], alpha=0.3, color='red',
                           label=f'p-value = {p_value:.4f}')
            ax.set_title('F-Distribution', fontsize=12, fontweight='bold')
            ax.set_xlabel('F-value', fontsize=11)
            ax.set_ylabel('Density', fontsize=11)
            ax.legend()
            ax.grid(True, alpha=0.3)
            
            st.pyplot(fig)
            plt.close(fig)
        
        st.divider()
        
        st.subheader("🔷 Comprehensive Results Plot")
        fig = anova.plot_results()
        st.pyplot(fig)
        plt.close(fig)

# PAGE 4: EXPORT
elif page == "💾 Export":
    if not st.session_state.data_entered or st.session_state.anova_obj is None:
        st.warning("⚠️ Please enter data first on the Data Entry page")
    else:
        st.header("💾 Export Results")
        anova = st.session_state.anova_obj
        
        col1, col2 = st.columns([2, 1])
        
        with col1:
            export_format = st.selectbox(
                "Export Format:",
                ["📄 Text File (.txt)", "📊 CSV File (.csv)", "📋 Markdown (.md)"]
            )
        
        with col2:
            filename = st.text_input("Filename:", value="anova_results")
        
        st.divider()
        
        if export_format == "📄 Text File (.txt)":
            # Generate text content
            text_content = "="*80 + "\n"
            text_content += "ONE-WAY ANOVA ANALYSIS RESULTS\n"
            text_content += "="*80 + "\n\n"
            
            # Descriptive statistics
            stats_dict = anova.get_descriptive_statistics()
            text_content += "DESCRIPTIVE STATISTICS BY GROUP\n"
            text_content += "-"*80 + "\n"
            for name, stat in stats_dict.items():
                text_content += f"\n{name}:\n"
                text_content += f"  N = {stat['n']}\n"
                text_content += f"  Mean = {stat['mean']:.4f}\n"
                text_content += f"  Std Dev = {stat['std']:.4f}\n"
                text_content += f"  Variance = {stat['variance']:.4f}\n"
                text_content += f"  Min = {stat['min']:.4f}\n"
                text_content += f"  Max = {stat['max']:.4f}\n"
                text_content += f"  Median = {stat['median']:.4f}\n"
            
            # ANOVA results
            results = anova.perform_anova(0.05)
            text_content += "\n\n" + "="*80 + "\n"
            text_content += "ANOVA RESULTS\n"
            text_content += "="*80 + "\n"
            text_content += f"\nSum of Squares:\n"
            text_content += f"  Between Groups (SSB) = {results['sum_of_squares']['between']:.4f}\n"
            text_content += f"  Within Groups (SSW) = {results['sum_of_squares']['within']:.4f}\n"
            text_content += f"  Total (SST) = {results['sum_of_squares']['total']:.4f}\n"
            text_content += f"\nDegrees of Freedom:\n"
            text_content += f"  Between Groups (df_B) = {results['degrees_of_freedom']['between']}\n"
            text_content += f"  Within Groups (df_W) = {results['degrees_of_freedom']['within']}\n"
            text_content += f"  Total (df_T) = {results['degrees_of_freedom']['total']}\n"
            text_content += f"\nMean Squares:\n"
            text_content += f"  Between Groups (MSB) = {results['mean_squares']['between']:.4f}\n"
            text_content += f"  Within Groups (MSW) = {results['mean_squares']['within']:.4f}\n"
            text_content += f"\nTest Statistics:\n"
            text_content += f"  F-statistic = {results['f_statistic']:.4f}\n"
            text_content += f"  p-value = {results['p_value']:.6f}\n"
            text_content += f"\nEffect Size:\n"
            text_content += f"  Eta-squared (η²) = {results['effect_size']['eta_squared']:.4f}\n"
            text_content += f"  Omega-squared (ω²) = {results['effect_size']['omega_squared']:.4f}\n"
            text_content += f"\nConclusion:\n"
            text_content += f"  {results['conclusion']}\n"
            text_content += "="*80 + "\n"
            
            st.text_area("📄 Text Content:", value=text_content, height=400, disabled=True)
            st.download_button(
                label="⬇️ Download TXT",
                data=text_content,
                file_name=f"{filename}.txt",
                mime="text/plain",
                use_container_width=True
            )
        
        elif export_format == "📊 CSV File (.csv)":
            stats_dict = anova.get_descriptive_statistics()
            csv_data = pd.DataFrame(stats_dict).T
            
            st.dataframe(csv_data, use_container_width=True)
            st.download_button(
                label="⬇️ Download CSV",
                data=csv_data.to_csv(),
                file_name=f"{filename}.csv",
                mime="text/csv",
                use_container_width=True
            )
        
        elif export_format == "📋 Markdown (.md)":
            md_content = "# One-Way ANOVA Analysis Results\n\n"
            
            results = anova.perform_anova(0.05)
            
            md_content += "## Summary Statistics\n\n"
            stats_dict = anova.get_descriptive_statistics()
            md_content += "| Group | N | Mean | Std Dev | Min | Max | Median |\n"
            md_content += "|-------|---|------|---------|-----|-----|--------|\n"
            
            for name, stat in stats_dict.items():
                md_content += f"| {name} | {stat['n']} | {stat['mean']:.4f} | {stat['std']:.4f} | {stat['min']:.4f} | {stat['max']:.4f} | {stat['median']:.4f} |\n"
            
            md_content += "\n## ANOVA Results\n\n"
            md_content += f"- **F-statistic**: {results['f_statistic']:.4f}\n"
            md_content += f"- **p-value**: {results['p_value']:.6f}\n"
            md_content += f"- **Effect Size (η²)**: {results['effect_size']['eta_squared']:.4f}\n"
            md_content += f"- **Effect Size (ω²)**: {results['effect_size']['omega_squared']:.4f}\n"
            md_content += f"- **Conclusion**: {results['conclusion']}\n"
            
            st.markdown(md_content)
            st.download_button(
                label="⬇️ Download Markdown",
                data=md_content,
                file_name=f"{filename}.md",
                mime="text/markdown",
                use_container_width=True
            )

# PAGE 5: ABOUT
elif page == "ℹ️ About":
    st.header("ℹ️ About One-Way ANOVA Calculator")
    
    st.markdown("""
    ### 📊 What is One-Way ANOVA?
    
    One-way ANOVA (Analysis of Variance) is a statistical test used to determine whether there are 
    significant differences between the means of three or more independent groups.
    
    **Null Hypothesis (H₀):** All group means are equal
    **Alternative Hypothesis (H₁):** At least one group mean differs significantly
    
    ### 🔬 Key Statistics Calculated
    
    - **Sum of Squares (SS)**: Measure of total variation
      - SSB (Between): Variation due to group differences
      - SSW (Within): Variation within groups (error)
      - SST (Total): Total variation
    
    - **Degrees of Freedom (df)**:
      - df_B = k - 1 (number of groups - 1)
      - df_W = N - k (total observations - number of groups)
    
    - **Mean Squares (MS)**: Variance estimates
      - MSB = SSB / df_B
      - MSW = SSW / df_W
    
    - **F-Statistic**: MSB / MSW
    
    - **p-value**: Probability of observing this F-statistic under the null hypothesis
    
    - **Effect Size**:
      - η² (eta-squared): Proportion of variance explained
      - ω² (omega-squared): Unbiased effect size estimate
    
    ### 📈 Interpretation Guide
    
    **P-Value:**
    - p < 0.05: Statistically significant (reject H₀)
    - p ≥ 0.05: Not significant (fail to reject H₀)
    
    **Effect Size (η²):**
    - 0.01: Small effect
    - 0.06: Medium effect
    - 0.14+: Large effect
    
    ### 🎯 How to Use This Calculator
    
    1. **Data Entry**: Input your group data using manual entry, CSV upload, or paste
    2. **Analysis**: View ANOVA table and statistical results
    3. **Visualizations**: Explore box plots, means plots, and F-distribution
    4. **Export**: Download results in TXT, CSV, or Markdown format
    
    ### ⚠️ Assumptions
    
    - **Independence**: Observations within and between groups are independent
    - **Normality**: Data in each group is approximately normally distributed
    - **Homogeneity of Variance**: Variance is similar across groups
    
    ### 👨‍💻 Author & License
    
    Created by [driababyy](https://github.com/driababyy)
    
    This application is open source and available under the MIT License.
    
    ### 📚 References
    
    - Fisher, R. A. (1918). "The Correlation between Relatives on the Supposition of Mendelian Inheritance."
    - Kruskal, W. H., & Wallis, W. A. (1952). "Use of Ranks in One-Criterion Variance Analysis."
    
    **Note**: This application is designed for educational and research purposes. 
    Always verify results and consult with a statistician for critical analyses.
    """)
    
    st.divider()
    
    col1, col2, col3 = st.columns(3)
    
    with col1:
        st.metric("💻 Python Libraries", "NumPy, SciPy, Matplotlib")
    
    with col2:
        st.metric("🎨 Framework", "Streamlit")
    
    with col3:
        st.metric("📅 Version", "1.0")
