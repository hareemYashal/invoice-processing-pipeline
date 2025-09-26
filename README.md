# 📄 Invoice Processing Pipeline

[![Python](https://img.shields.io/badge/python-3.8+-blue.svg)](https://www.python.org/downloads/)
[![License](https://img.shields.io/badge/license-MIT-green.svg)](LICENSE)

A simple command-line tool for processing invoices using Reducto AI. Upload files, get structured data extraction, and automatic vendor detection.

## ✨ Features

- **🤖 Multi-Vendor Support**: Automatic detection of UNFI, KeHE, Big Geyser, and generic invoices
- **⚡ Fast Processing**: Quick file processing with detailed results
- **📁 Multiple Formats**: Support for PDF, Excel, Word, and Image files
- **💾 Database Tracking**: SQLite database for processing history
- **🛡️ Error Handling**: Comprehensive error tracking and file management

## 📁 Core Files

```
├── process_file.py                  # Interactive file processor
├── quick_process.py                 # Quick single file processor
├── pipeline_service.py              # Main pipeline service
├── config.py                        # Configuration management
├── database.py                      # Database operations
├── vendor_detector.py               # Vendor detection logic
├── file_manager.py                  # File management utilities
├── reducto_document_processor.py    # Reducto AI integration
├── requirements.txt                 # Python dependencies
├── env_example.txt                  # Environment template
└── README.md                        # This file
```

## 🚀 Quick Start

### Prerequisites
- Python 3.8 or higher
- Reducto API key (get one at [Reducto AI](https://platform.reducto.ai))

### Installation

1. **Clone the repository:**
```bash
git clone https://github.com/yourusername/invoice-processing-pipeline.git
cd invoice-processing-pipeline
```

2. **Install dependencies:**
```bash
pip install -r requirements.txt
```

3. **Set up environment variables:**
```bash
# Copy the example environment file
cp env_example.txt .env

# Edit .env and add your Reducto API key
echo "REDUCTO_API_KEY=your_api_key_here" >> .env
```

4. **Run tests to verify installation:**
```bash
python test_pipeline.py
```


## 🎯 Usage

### 1. 📁 Interactive File Processing (Recommended)

```bash
python process_file.py
```
- Prompts you to enter file path
- Shows detailed results
- Allows processing multiple files

### 2. ⚡ Quick Single File Processing

```bash
python quick_process.py "C:\path\to\your\invoice.pdf"
```
- Process single file directly
- Fast and simple


## 📁 Supported File Types
- **PDF**: `.pdf`
- **Excel**: `.xlsx`, `.xls`
- **Word**: `.docx`
- **Images**: `.png`, `.jpg`, `.jpeg`

## 🔧 Setup

### 1. Set API Key
```bash
# Create .env file with your API key
echo REDUCTO_API_KEY=8f2b927bb8954faa7176cf414e81eb0dd14742ede9679966868599c971c83d33baaa99bf61d82ac55808f14a3ffe6460 > .env
```


## 📝 Example Usage

### Interactive Mode (Recommended)
```bash
python process_file.py
# Follow prompts to enter file path
```

### Quick Process
```bash
python quick_process.py "C:\Users\YourName\Documents\invoice.pdf"
```

## 🚨 Troubleshooting

1. **API Key**: Ensure `REDUCTO_API_KEY` is set correctly
2. **File Path**: Check file path is correct and file exists
3. **File Format**: Use supported file types (PDF, Excel, Word, Images)
4. **Logs**: Check console output for error messages

## 📄 License

MIT License - see [LICENSE](LICENSE) file for details.