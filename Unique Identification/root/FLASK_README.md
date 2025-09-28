# Behavioral Analysis Flask Web Application

A comprehensive web application for analyzing student behavioral patterns across multiple classroom videos using computer vision and machine learning techniques.

## 🚀 Features

### Core Functionality
- **Multi-Video Analysis**: Process and analyze multiple classroom videos simultaneously
- **Real-time Progress Tracking**: Monitor analysis progress with live updates
- **Individual Student Tracking**: Track and analyze individual student behaviors across videos
- **Classroom Type Classification**: Automatically classify videos as Lecture, Activity, or Chaos
- **Cross-Video Comparison**: Compare behavioral patterns across different videos
- **Data Export**: Export analysis results in JSON format

### Analysis Types
1. **Enhanced Tracking**: Maximum student detection with optimized parameters
2. **Behavioral Tracking**: Standard behavioral analysis with visual annotations

### Behavioral Patterns Detected
- Attentive, Distracted, Fidgety, Restless
- Sleeping, Talking, Writing, Phone Use
- Engaged, Confused, Bored, Reading
- Listening, Thinking, Nodding, Shaking Head
- And 20+ more behavioral patterns

## 📋 Prerequisites

- Python 3.8 or higher
- OpenCV with face detection capabilities
- Flask web framework
- Modern web browser with JavaScript enabled

## 🛠️ Installation

1. **Clone or navigate to the project directory**:
   ```bash
   cd root
   ```

2. **Install Python dependencies**:
   ```bash
   pip install -r flask_requirements.txt
   ```

3. **Ensure video files are in the data directory**:
   ```
   root/data/
   ├── Lecture1.mp4
   ├── Activity2.mp4
   ├── Choas.mp4
   └── ... (other video files)
   ```

## 🚀 Running the Application

1. **Start the Flask server**:
   ```bash
   python flask_app.py
   ```

2. **Access the web interface**:
   Open your browser and navigate to: `http://localhost:5000`

3. **The application will automatically**:
   - Scan the `data/` directory for video files
   - Display available videos in the interface
   - Show video metadata (size, duration, FPS)

## 📊 Using the Application

### 1. Video Selection and Analysis
- **Select Analysis Type**: Choose between "Enhanced Tracking" or "Behavioral Tracking"
- **Select Video**: Click on a video from the list to select it
- **Start Analysis**: Click "Start Analysis" to begin processing
- **Monitor Progress**: Watch real-time progress updates

### 2. Viewing Results

#### Overview Tab
- **Statistics**: Students detected, processing time, FPS
- **Classroom Type**: Automatic classification with confidence score
- **Behavior Distribution**: Pie chart showing behavior patterns
- **Individual Students**: List of detected students with their behaviors

#### Individual Students Tab
- **Student Cards**: Click on any student to view detailed analysis
- **Cross-Video Analysis**: See how each student behaves across different videos
- **Behavior Consistency**: Track if students show consistent patterns

#### Classroom Types Tab
- **Grouped Analysis**: Videos grouped by classroom type (Lecture, Activity, Chaos)
- **Type Characteristics**: See what makes each classroom type unique

#### Comparison Tab
- **Multi-Video Comparison**: Compare all analyzed videos side by side
- **Engagement Metrics**: Overall engagement scores across videos
- **Behavior Patterns**: Aggregate behavior analysis across all videos

### 3. Data Export
- **Export Results**: Download analysis results as JSON files
- **Comprehensive Data**: Includes all behavioral metrics and classifications

## 🔧 API Endpoints

### Video Management
- `GET /api/videos` - Get list of available videos
- `POST /api/analyze` - Start video analysis
- `GET /api/status/<video_path>` - Get analysis progress
- `GET /api/results/<video_path>` - Get analysis results

### Analysis and Comparison
- `GET /api/compare` - Compare all analyzed videos
- `GET /api/student/<student_id>` - Get individual student analysis
- `GET /api/classroom/<classroom_type>` - Get classroom type analysis
- `GET /api/export/<video_path>` - Export results to file

## 📁 Project Structure

```
root/
├── flask_app.py                 # Main Flask application
├── flask_requirements.txt       # Python dependencies
├── templates/
│   └── index.html              # Main web interface
├── static/
│   ├── css/
│   │   └── style.css           # Application styles
│   └── js/
│       └── app.js              # Frontend JavaScript
├── data/                       # Video files directory
├── exports/                    # Exported results directory
├── enhanced_behavioral_tracking.py
├── behavioral_tracking_system.py
└── src/                        # Source modules
    ├── behavioral_analysis.py
    ├── improved_student_analysis.py
    └── visual_annotations.py
```

## 🎯 Key Features Explained

### Classroom Type Classification
The system automatically classifies videos into three types:

1. **Lecture**: High attention, minimal movement, organized seating
2. **Activity**: Interactive engagement, front clustering, active participation
3. **Chaos**: High movement, random behaviors, scattered positions

### Individual Student Analysis
- **Behavior Tracking**: Real-time behavior pattern recognition
- **Attention Scoring**: Multi-factor attention calculation
- **Movement Analysis**: Track and analyze student movement patterns
- **Cross-Video Consistency**: See how students behave across different sessions

### Real-time Processing
- **Progress Monitoring**: Live updates during video processing
- **Performance Metrics**: FPS tracking and processing time analysis
- **Error Handling**: Graceful error handling and user feedback

## 🔍 Technical Details

### Behavioral Analysis Engine
- **Face Detection**: OpenCV Haar cascades for face detection
- **Student Recognition**: Face recognition and tracking across frames
- **Behavior Classification**: 30+ behavioral pattern recognition
- **Attention Scoring**: Multi-factor attention calculation algorithm

### Web Interface
- **Responsive Design**: Works on desktop and mobile devices
- **Interactive Charts**: Chart.js for data visualization
- **Real-time Updates**: WebSocket-like polling for progress updates
- **Modern UI**: Bootstrap 5 with custom styling

## 🐛 Troubleshooting

### Common Issues

1. **Videos not loading**:
   - Ensure video files are in the `data/` directory
   - Check video file formats (MP4, AVI, MOV supported)
   - Verify file permissions

2. **Analysis fails**:
   - Check if OpenCV can read the video file
   - Ensure sufficient disk space
   - Check console for error messages

3. **Slow performance**:
   - Reduce video resolution or length
   - Close other applications
   - Check system resources

### Performance Optimization
- **Frame Skipping**: The system processes every 2nd frame for speed
- **Memory Management**: Automatic cleanup of processing data
- **Progress Limiting**: Demo mode limits to 1000 frames per video

## 📈 Future Enhancements

- **Real-time Video Streaming**: Process live video feeds
- **Advanced Analytics**: Machine learning-based behavior prediction
- **Multi-classroom Support**: Analyze multiple classrooms simultaneously
- **Mobile App**: Native mobile application
- **Database Integration**: Store results in database for long-term analysis

## 🤝 Contributing

1. Fork the repository
2. Create a feature branch
3. Make your changes
4. Test thoroughly
5. Submit a pull request

## 📄 License

This project is part of the Code Odyssey Final project. Please refer to the main project documentation for licensing information.

## 🆘 Support

For issues and questions:
1. Check the troubleshooting section
2. Review the console logs
3. Check the Flask application logs
4. Ensure all dependencies are properly installed

---

**Note**: This application is designed for educational and research purposes. Ensure you have proper permissions before analyzing classroom videos.
