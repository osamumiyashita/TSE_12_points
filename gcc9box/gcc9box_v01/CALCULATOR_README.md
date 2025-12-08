# Calculator Module - MIT License (Commercial Use Free)

## 📋 Overview
A professional calculator module integrated into the EVA Projection application, available for commercial use under the MIT License.

## 🎯 Features

### Basic Operations
- **Addition** (+)
- **Subtraction** (-)
- **Multiplication** (×)
- **Division** (÷)
- **Percentage** (%)
- **Square Root** (√)
- **Sign Change** (±)

### Memory Functions
- **MC** - Memory Clear
- **MR** - Memory Recall
- **M+** - Memory Add
- **M-** - Memory Subtract

### Advanced Features
- **Calculation History** - Keeps track of last 10 calculations
- **Copy to Clipboard** - One-click copy of results
- **Backspace** - Remove last digit
- **Clear (C)** - Clear current entry
- **All Clear (AC)** - Clear everything including memory

## 📍 Location
The calculator button is located next to the **入力モード選択** (Input Mode Selection) section.

## 🎮 How to Use

1. **Open Calculator**: Click the "🧮 電卓を開く" button
2. **Perform Calculations**: Use the calculator buttons or keyboard
3. **Copy Result**: Click "📋 コピー" to copy the result
4. **Paste**: Use Ctrl+V (Windows) or Cmd+V (Mac) to paste into input fields
5. **Close**: Click "❌ 閉じる" to close the calculator

## 💾 Memory Operations

- Store a value: Display the number and press **M+**
- Recall stored value: Press **MR**
- Clear memory: Press **MC**
- Subtract from memory: Display the number and press **M-**

## 🔢 Decimal Precision
The calculator maintains up to 10 decimal places for accuracy, automatically removing trailing zeros.

## 📝 License

MIT License - Free for Commercial Use

```
MIT License

Copyright (c) 2024 J-Phoenix Research Inc.

Permission is hereby granted, free of charge, to any person obtaining a copy
of this software and associated documentation files (the "Software"), to deal
in the Software without restriction, including without limitation the rights
to use, copy, modify, merge, publish, distribute, sublicense, and/or sell
copies of the Software.
```

## 🌐 Browser Compatibility
- Chrome/Edge (Recommended)
- Firefox
- Safari
- Opera

## 📦 Technical Details

### Files
- `calculator.py` - Main calculator module
- `app.py` - Integration with main application

### Dependencies
- streamlit
- math (Python standard library)

### Integration
```python
from calculator import render_calculator

# In your Streamlit app
result = render_calculator()
```

## 🎨 Customization
The calculator appearance can be customized by modifying the CSS in the `render_calculator()` function.

## 🐛 Known Limitations
- Clipboard functionality requires HTTPS in some browsers
- Maximum display length is limited by screen width
- History is cleared when the app refreshes