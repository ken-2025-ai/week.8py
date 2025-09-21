# CORD-19 Data Analysis Project
# Complete implementation following the step-by-step tasks

import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import seaborn as sns
from collections import Counter
from wordcloud import WordCloud
import streamlit as st
import plotly.express as px
import plotly.graph_objects as go
from datetime import datetime
import re
import warnings
warnings.filterwarnings('ignore')

# Set style for matplotlib
plt.style.use('default')
sns.set_palette("husl")

class CORD19Analyzer:
    def __init__(self, data_path=None):
        """Initialize the CORD-19 analyzer"""
        self.df = None
        self.cleaned_df = None
        self.data_path = data_path
        
    def load_data(self, file_path='metadata.csv'):
        """
        Part 1: Load and examine the CORD-19 metadata
        """
        try:
            print("Loading CORD-19 metadata...")
            self.df = pd.read_csv(file_path, low_memory=False)
            print(f"✓ Data loaded successfully!")
            print(f"Dataset shape: {self.df.shape}")
            return self.df
        except FileNotFoundError:
            print("⚠️  metadata.csv not found. Creating sample data for demonstration...")
            self.df = self._create_sample_data()
            return self.df
    
    def _create_sample_data(self):
        """Create sample data that mimics CORD-19 structure for demonstration"""
        np.random.seed(42)
        n_papers = 5000
        
        # Sample journals
        journals = [
            'Nature', 'Science', 'Cell', 'The Lancet', 'New England Journal of Medicine',
            'PLOS ONE', 'Nature Medicine', 'Science Translational Medicine', 
            'Cell Host & Microbe', 'Journal of Virology', 'Virology', 'PNAS'
        ]
        
        # Generate sample data
        data = {
            'cord_uid': [f'cord-{i:06d}' for i in range(n_papers)],
            'title': [self._generate_covid_title() for _ in range(n_papers)],
            'abstract': [self._generate_abstract() if np.random.random() > 0.1 else np.nan 
                        for _ in range(n_papers)],
            'authors': [self._generate_authors() if np.random.random() > 0.05 else np.nan 
                       for _ in range(n_papers)],
            'journal': [np.random.choice(journals) if np.random.random() > 0.1 else np.nan 
                       for _ in range(n_papers)],
            'publish_time': [self._generate_date() for _ in range(n_papers)],
            'source_x': [np.random.choice(['PMC', 'Elsevier', 'ArXiv', 'WHO']) 
                        for _ in range(n_papers)],
            'doi': [f'10.1000/{np.random.randint(1000, 9999)}/{np.random.randint(100, 999)}' 
                   if np.random.random() > 0.2 else np.nan for _ in range(n_papers)]
        }
        
        return pd.DataFrame(data)
    
    def _generate_covid_title(self):
        """Generate realistic COVID-19 research paper titles"""
        covid_terms = [
            'COVID-19', 'SARS-CoV-2', 'coronavirus', 'pandemic', 'viral infection',
            'respiratory syndrome', 'spike protein', 'vaccine', 'immunity', 'transmission'
        ]
        methods = [
            'analysis', 'study', 'investigation', 'research', 'examination',
            'characterization', 'evaluation', 'assessment', 'modeling'
        ]
        contexts = [
            'clinical trial', 'epidemiological study', 'molecular analysis',
            'population study', 'in vitro study', 'computational model',
            'systematic review', 'meta-analysis'
        ]
        
        title_templates = [
            f"{np.random.choice(covid_terms)} {np.random.choice(methods)}: {np.random.choice(contexts)}",
            f"{np.random.choice(methods).title()} of {np.random.choice(covid_terms)} {np.random.choice(contexts)}",
            f"{np.random.choice(contexts).title()} on {np.random.choice(covid_terms)} {np.random.choice(methods)}"
        ]
        
        return np.random.choice(title_templates)
    
    def _generate_abstract(self):
        """Generate sample abstract text"""
        return "Sample abstract text for COVID-19 research paper. " * np.random.randint(5, 20)
    
    def _generate_authors(self):
        """Generate sample author names"""
        first_names = ['John', 'Jane', 'Michael', 'Sarah', 'David', 'Emily', 'Robert', 'Lisa']
        last_names = ['Smith', 'Johnson', 'Williams', 'Brown', 'Jones', 'Garcia', 'Miller', 'Davis']
        n_authors = np.random.randint(1, 6)
        authors = [f"{np.random.choice(first_names)} {np.random.choice(last_names)}" 
                  for _ in range(n_authors)]
        return "; ".join(authors)
    
    def _generate_date(self):
        """Generate random publication dates"""
        start_date = datetime(2019, 12, 1)
        end_date = datetime(2023, 12, 31)
        time_between = end_date - start_date
        days_between = time_between.days
        random_days = np.random.randint(0, days_between)
        return (start_date + pd.Timedelta(days=random_days)).strftime('%Y-%m-%d')
    
    def explore_data(self):
        """
        Part 1: Basic data exploration
        """
        if self.df is None:
            print("Please load data first using load_data()")
            return
        
        print("=" * 60)
        print("PART 1: DATA EXPLORATION")
        print("=" * 60)
        
        print(f"\n📊 Dataset Overview:")
        print(f"   • Shape: {self.df.shape}")
        print(f"   • Columns: {len(self.df.columns)}")
        print(f"   • Memory usage: {self.df.memory_usage(deep=True).sum() / 1024**2:.2f} MB")
        
        print(f"\n📋 Column Information:")
        print(self.df.dtypes)
        
        print(f"\n🔍 First 5 rows:")
        display_cols = ['title', 'journal', 'publish_time', 'authors']
        available_cols = [col for col in display_cols if col in self.df.columns]
        print(self.df[available_cols].head())
        
        print(f"\n❌ Missing Values:")
        missing_data = self.df.isnull().sum()
        missing_pct = (missing_data / len(self.df)) * 100
        missing_df = pd.DataFrame({
            'Missing Count': missing_data,
            'Percentage': missing_pct
        }).sort_values('Missing Count', ascending=False)
        print(missing_df[missing_df['Missing Count'] > 0])
        
        print(f"\n📈 Basic Statistics:")
        numeric_cols = self.df.select_dtypes(include=[np.number]).columns
        if len(numeric_cols) > 0:
            print(self.df[numeric_cols].describe())
        else:
            print("No numeric columns found for statistics")
    
    def clean_data(self):
        """
        Part 2: Data cleaning and preparation
        """
        if self.df is None:
            print("Please load data first using load_data()")
            return
        
        print("\n" + "=" * 60)
        print("PART 2: DATA CLEANING")
        print("=" * 60)
        
        # Start with a copy of original data
        self.cleaned_df = self.df.copy()
        
        print(f"\n🧹 Cleaning process:")
        
        # 1. Handle missing data
        print(f"   • Original shape: {self.cleaned_df.shape}")
        
        # Remove rows where title is missing (essential field)
        if 'title' in self.cleaned_df.columns:
            initial_count = len(self.cleaned_df)
            self.cleaned_df = self.cleaned_df.dropna(subset=['title'])
            print(f"   • Removed {initial_count - len(self.cleaned_df)} rows with missing titles")
        
        # 2. Convert date columns
        if 'publish_time' in self.cleaned_df.columns:
            print("   • Converting publish_time to datetime...")
            self.cleaned_df['publish_time'] = pd.to_datetime(
                self.cleaned_df['publish_time'], 
                errors='coerce'
            )
            
            # Extract year for analysis
            self.cleaned_df['year'] = self.cleaned_df['publish_time'].dt.year
            print(f"   • Extracted publication years")
        
        # 3. Create new columns for analysis
        if 'title' in self.cleaned_df.columns:
            self.cleaned_df['title_word_count'] = (
                self.cleaned_df['title']
                .fillna('')
                .apply(lambda x: len(str(x).split()))
            )
            print("   • Added title word count column")
        
        if 'abstract' in self.cleaned_df.columns:
            self.cleaned_df['abstract_word_count'] = (
                self.cleaned_df['abstract']
                .fillna('')
                .apply(lambda x: len(str(x).split()))
            )
            print("   • Added abstract word count column")
        
        print(f"   • Final shape: {self.cleaned_df.shape}")
        print(f"   ✓ Data cleaning completed!")
        
        return self.cleaned_df
    
    def analyze_data(self):
        """
        Part 3: Data analysis
        """
        if self.cleaned_df is None:
            print("Please clean data first using clean_data()")
            return
        
        print("\n" + "=" * 60)
        print("PART 3: DATA ANALYSIS")
        print("=" * 60)
        
        results = {}
        
        # 1. Publications by year
        if 'year' in self.cleaned_df.columns:
            year_counts = self.cleaned_df['year'].value_counts().sort_index()
            results['year_counts'] = year_counts
            print(f"\n📅 Publications by Year:")
            print(year_counts.head(10))
        
        # 2. Top journals
        if 'journal' in self.cleaned_df.columns:
            journal_counts = (
                self.cleaned_df['journal']
                .value_counts()
                .head(10)
            )
            results['top_journals'] = journal_counts
            print(f"\n📰 Top 10 Journals:")
            print(journal_counts)
        
        # 3. Publication sources
        if 'source_x' in self.cleaned_df.columns:
            source_counts = self.cleaned_df['source_x'].value_counts()
            results['source_counts'] = source_counts
            print(f"\n📚 Publications by Source:")
            print(source_counts)
        
        # 4. Word frequency in titles
        if 'title' in self.cleaned_df.columns:
            print(f"\n📝 Analyzing title keywords...")
            all_titles = ' '.join(self.cleaned_df['title'].fillna('').astype(str))
            # Simple word extraction (remove common words)
            words = re.findall(r'\b[A-Za-z]{3,}\b', all_titles.lower())
            
            # Common stop words to exclude
            stop_words = {
                'the', 'and', 'for', 'are', 'with', 'this', 'that', 'from',
                'they', 'been', 'have', 'were', 'said', 'each', 'which',
                'their', 'time', 'will', 'about', 'can', 'may', 'use', 'her',
                'than', 'now', 'find', 'who', 'did', 'get', 'come', 'made',
                'may', 'take', 'over', 'think', 'where', 'much', 'your', 'way',
                'work', 'life', 'only', 'without', 'should', 'never', 'after'
            }
            
            filtered_words = [word for word in words if word not in stop_words]
            word_freq = Counter(filtered_words)
            results['word_frequency'] = dict(word_freq.most_common(20))
            
            print("Top 10 words in titles:")
            for word, count in word_freq.most_common(10):
                print(f"   {word}: {count}")
        
        self.analysis_results = results
        return results
    
    def create_visualizations(self):
        """
        Part 3: Create visualizations
        """
        if not hasattr(self, 'analysis_results'):
            print("Please run analyze_data() first")
            return
        
        print("\n" + "=" * 60)
        print("CREATING VISUALIZATIONS")
        print("=" * 60)
        
        # Set up the plotting area
        fig, axes = plt.subplots(2, 2, figsize=(15, 12))
        fig.suptitle('CORD-19 Dataset Analysis', fontsize=16, fontweight='bold')
        
        # 1. Publications over time
        if 'year_counts' in self.analysis_results:
            ax1 = axes[0, 0]
            year_data = self.analysis_results['year_counts']
            years = year_data.index
            counts = year_data.values
            
            ax1.plot(years, counts, marker='o', linewidth=2, markersize=6)
            ax1.set_title('Publications by Year', fontweight='bold')
            ax1.set_xlabel('Year')
            ax1.set_ylabel('Number of Publications')
            ax1.grid(True, alpha=0.3)
            
            # Highlight peak year
            max_year = year_data.idxmax()
            max_count = year_data.max()
            ax1.annotate(f'Peak: {max_count} papers\nin {max_year}', 
                        xy=(max_year, max_count),
                        xytext=(max_year, max_count + max_count*0.1),
                        arrowprops=dict(arrowstyle='->', color='red'),
                        fontsize=9, ha='center')
        
        # 2. Top journals
        if 'top_journals' in self.analysis_results:
            ax2 = axes[0, 1]
            journal_data = self.analysis_results['top_journals'].head(8)
            
            bars = ax2.barh(range(len(journal_data)), journal_data.values)
            ax2.set_yticks(range(len(journal_data)))
            ax2.set_yticklabels([j[:30] + '...' if len(j) > 30 else j 
                               for j in journal_data.index], fontsize=8)
            ax2.set_title('Top 8 Publishing Journals', fontweight='bold')
            ax2.set_xlabel('Number of Papers')
            
            # Add value labels on bars
            for i, bar in enumerate(bars):
                width = bar.get_width()
                ax2.text(width + width*0.01, bar.get_y() + bar.get_height()/2, 
                        f'{int(width)}', ha='left', va='center', fontsize=8)
        
        # 3. Source distribution
        if 'source_counts' in self.analysis_results:
            ax3 = axes[1, 0]
            source_data = self.analysis_results['source_counts']
            
            wedges, texts, autotexts = ax3.pie(source_data.values, 
                                              labels=source_data.index,
                                              autopct='%1.1f%%',
                                              startangle=90)
            ax3.set_title('Distribution by Source', fontweight='bold')
            
            # Improve text visibility
            for autotext in autotexts:
                autotext.set_color('white')
                autotext.set_fontweight('bold')
        
        # 4. Word frequency
        if 'word_frequency' in self.analysis_results:
            ax4 = axes[1, 1]
            word_data = self.analysis_results['word_frequency']
            words = list(word_data.keys())[:10]
            freqs = list(word_data.values())[:10]
            
            bars = ax4.bar(range(len(words)), freqs)
            ax4.set_xticks(range(len(words)))
            ax4.set_xticklabels(words, rotation=45, ha='right', fontsize=8)
            ax4.set_title('Top 10 Words in Titles', fontweight='bold')
            ax4.set_ylabel('Frequency')
            
            # Add value labels on bars
            for bar in bars:
                height = bar.get_height()
                ax4.text(bar.get_x() + bar.get_width()/2., height + height*0.01,
                        f'{int(height)}', ha='center', va='bottom', fontsize=8)
        
        plt.tight_layout()
        plt.show()
        
        # Create word cloud if possible
        self._create_wordcloud()
    
    def _create_wordcloud(self):
        """Create a word cloud from titles"""
        if 'word_frequency' in self.analysis_results:
            try:
                print("\n🎨 Generating word cloud...")
                
                # Create word cloud
                wordcloud = WordCloud(
                    width=800, 
                    height=400, 
                    background_color='white',
                    colormap='viridis',
                    max_words=100
                ).generate_from_frequencies(self.analysis_results['word_frequency'])
                
                # Display word cloud
                plt.figure(figsize=(12, 6))
                plt.imshow(wordcloud, interpolation='bilinear')
                plt.axis('off')
                plt.title('Word Cloud: Most Common Words in Paper Titles', 
                         fontsize=14, fontweight='bold', pad=20)
                plt.tight_layout()
                plt.show()
                
                print("   ✓ Word cloud generated!")
                
            except ImportError:
                print("   ⚠️  WordCloud library not available. Install with: pip install wordcloud")
            except Exception as e:
                print(f"   ❌ Error creating word cloud: {e}")

def create_streamlit_app():
    """
    Part 4: Streamlit Application
    This function contains the Streamlit app code
    Save this as a separate file (app.py) to run with: streamlit run app.py
    """
    app_code = '''
import streamlit as st
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
from datetime import datetime
import numpy as np

# Configure page
st.set_page_config(
    page_title="CORD-19 Data Explorer",
    page_icon="🦠",
    layout="wide"
)

# Title and description
st.title("🦠 CORD-19 Data Explorer")
st.markdown("""
**Explore COVID-19 Research Papers Dataset**

This application provides an interactive exploration of the CORD-19 dataset, 
containing metadata for research papers related to COVID-19 and coronavirus research.
""")

# Sidebar
st.sidebar.header("📊 Controls")

@st.cache_data
def load_sample_data():
    """Load or create sample data"""
    # This would normally load your metadata.csv
    # For demo purposes, we'll create sample data
    np.random.seed(42)
    n_papers = 1000
    
    journals = ['Nature', 'Science', 'Cell', 'The Lancet', 'NEJM', 'PLOS ONE']
    sources = ['PMC', 'Elsevier', 'ArXiv', 'WHO']
    
    data = {
        'title': [f'COVID-19 Research Paper {i}' for i in range(n_papers)],
        'journal': np.random.choice(journals, n_papers),
        'year': np.random.choice(range(2019, 2024), n_papers),
        'source': np.random.choice(sources, n_papers),
        'abstract_length': np.random.normal(200, 50, n_papers).astype(int)
    }
    
    return pd.DataFrame(data)

# Load data
df = load_sample_data()

# Sidebar filters
st.sidebar.subheader("🔍 Filters")
year_range = st.sidebar.slider(
    "Select Year Range",
    min_value=int(df['year'].min()),
    max_value=int(df['year'].max()),
    value=(2020, 2022)
)

selected_journals = st.sidebar.multiselect(
    "Select Journals",
    options=df['journal'].unique(),
    default=df['journal'].unique()[:3]
)

# Filter data
filtered_df = df[
    (df['year'] >= year_range[0]) & 
    (df['year'] <= year_range[1]) &
    (df['journal'].isin(selected_journals))
]

# Main content
col1, col2, col3 = st.columns(3)

with col1:
    st.metric("Total Papers", len(filtered_df))
with col2:
    st.metric("Journals", len(filtered_df['journal'].unique()))
with col3:
    st.metric("Year Range", f"{year_range[1] - year_range[0] + 1} years")

# Visualizations
st.header("📈 Visualizations")

# Publications by year
st.subheader("Publications Over Time")
year_counts = filtered_df['year'].value_counts().sort_index()
fig_timeline = px.line(
    x=year_counts.index, 
    y=year_counts.values,
    title="Number of Publications by Year"
)
fig_timeline.update_layout(xaxis_title="Year", yaxis_title="Number of Papers")
st.plotly_chart(fig_timeline, use_container_width=True)

# Two columns for additional charts
col1, col2 = st.columns(2)

with col1:
    st.subheader("Top Journals")
    journal_counts = filtered_df['journal'].value_counts().head(10)
    fig_journals = px.bar(
        x=journal_counts.values,
        y=journal_counts.index,
        orientation='h',
        title="Papers by Journal"
    )
    fig_journals.update_layout(yaxis_title="Journal", xaxis_title="Number of Papers")
    st.plotly_chart(fig_journals, use_container_width=True)

with col2:
    st.subheader("Source Distribution")
    source_counts = filtered_df['source'].value_counts()
    fig_sources = px.pie(
        values=source_counts.values,
        names=source_counts.index,
        title="Distribution by Source"
    )
    st.plotly_chart(fig_sources, use_container_width=True)

# Data table
st.header("📋 Sample Data")
st.write("Filtered dataset preview:")
st.dataframe(
    filtered_df.head(100),
    use_container_width=True
)

# Download button
csv = filtered_df.to_csv(index=False)
st.download_button(
    label="📥 Download Filtered Data as CSV",
    data=csv,
    file_name=f'cord19_filtered_{datetime.now().strftime("%Y%m%d_%H%M%S")}.csv',
    mime='text/csv'
)

# Footer
st.markdown("---")
st.markdown("**Data Source:** CORD-19 Dataset | **Built with:** Streamlit & Python")
'''
    
    return app_code

def main():
    """
    Main function to run the complete analysis pipeline
    """
    print("🦠 CORD-19 Data Analysis Project")
    print("=" * 60)
    
    # Initialize analyzer
    analyzer = CORD19Analyzer()
    
    # Part 1: Load and explore data
    analyzer.load_data()  # Will create sample data if metadata.csv not found
    analyzer.explore_data()
    
    # Part 2: Clean data
    analyzer.clean_data()
    
    # Part 3: Analyze and visualize
    analyzer.analyze_data()
    analyzer.create_visualizations()
    
    # Part 4: Generate Streamlit app code
    print("\n" + "=" * 60)
    print("PART 4: STREAMLIT APPLICATION")
    print("=" * 60)
    print("\n📱 Streamlit app code generated!")
    print("To run the Streamlit app:")
    print("1. Save the app code to a file named 'app.py'")
    print("2. Run: streamlit run app.py")
    
    app_code = create_streamlit_app()
    
    # Save app code to file
    try:
        with open('streamlit_app.py', 'w') as f:
            f.write(app_code)
        print("✓ Streamlit app saved as 'streamlit_app.py'")
    except Exception as e:
        print(f"❌ Could not save app file: {e}")
        print("You can copy the app code from the output above")
    
    print("\n" + "=" * 60)
    print("ANALYSIS COMPLETE! 🎉")
    print("=" * 60)
    print("\nProject Summary:")
    print("✓ Data loading and exploration completed")
    print("✓ Data cleaning and preparation completed")
    print("✓ Analysis and visualizations generated")
    print("✓ Streamlit application code created")
    
    print(f"\nTo get started:")
    print(f"1. Download metadata.csv from CORD-19 dataset")
    print(f"2. Place it in the same directory as this script")
    print(f"3. Run this script again to analyze real data")
    print(f"4. Run 'streamlit run streamlit_app.py' for the web app")

if __name__ == "__main__":
    main()