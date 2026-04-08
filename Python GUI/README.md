---
noteId: "e32f4f70334311f18e884124c4337347"
tags: []

---

# Document Classifier GUI

A desktop application for classifying documents using Azure Functions backend.

## Features

- **Tabbed Interface**: Separate Production and HR environments
- **Document Selection**: Browse and select files from your local system
- **Azure Integration**: Send documents to Azure Functions for classification
- **Auto-Rename**: Automatically rename files based on classification results
- **Batch Processing**: Process multiple documents at once
- **Logging**: Detailed output of all operations

## Requirements

- Python 3.8+
- Azure Functions endpoint and API key
- Supported document formats: PDF, PNG, JPG, JPEG, TIFF, BMP

## Setup

1. **Install dependencies**:
   ```bash
   pip install -r requirements.txt
   ```

2. **Configure Azure endpoints**:
   Edit `config/config.yaml` and add your Azure Function URLs and API keys:
   ```yaml
   azure:
     production:
       function_url: "https://your-production-function.azurewebsites.net/api/classify"
       api_key: "your-api-key-here"
     hr:
       function_url: "https://your-hr-function.azurewebsites.net/api/classify"
       api_key: "your-api-key-here"
   ```

3. **Run the application**:
   ```bash
   python main.py
   ```

## Usage

1. **Select an Environment**: Choose between Production or HR tabs
2. **Browse Files**: Click "Browse Files" to select a folder containing documents
3. **Select Documents**: Choose which documents you want to classify
4. **Classify**: Click "Classify Selected" to send documents to Azure
5. **View Results**: Files will be renamed with their classification in the filename

## File Structure

```
.
├── main.py                 # Main application entry point
├── requirements.txt        # Python dependencies
├── config/
│   └── config.yaml        # Configuration file
└── src/
    ├── config_manager.py  # Configuration management
    ├── azure_client.py    # Azure Functions client
    ├── file_manager.py    # File operations
```

## Azure Function Expected Response

Your Azure Function should return JSON in the following format:

```json
{
  "classification": "document_type",
  "confidence": 0.95
}
```

## Troubleshooting

- **Connection errors**: Verify your Azure Function URL and internet connection
- **Authentication errors**: Check your API key in the config file
- **File not found**: Ensure files are in a supported format and the path is correct

## Future Enhancements

- Support for more file formats
- Batch configuration management
- Classification history and reporting
- Advanced filtering and search
