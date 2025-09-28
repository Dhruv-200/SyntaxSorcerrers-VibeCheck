# Classroom Video Analytics System

A comprehensive system for automated analysis of classroom videos to track student presence, measure engagement levels, and categorize different types of classroom activities. This system helps facilitators and program managers understand classroom dynamics without manual administrative work.

## Features

### 🎯 Core Capabilities

1. **Individual Person Identification & Tracking**
   - Track each person individually throughout the video
   - Assign unique IDs to detected people
   - Monitor individual engagement and activity patterns
   - Analyze personality traits and behavioral consistency

2. **Person-to-Person Interaction Analysis**
   - Detect and analyze interactions between individuals
   - Classify interaction types: conversation, collaboration, conflict, isolation
   - Measure interaction distances and engagement levels
   - Visualize interaction networks and social dynamics

3. **Advanced Object Detection**
   - Detect faces, eyes, hands, and other objects
   - Track object presence and movement
   - Analyze object interactions with people
   - Generate object detection confidence scores

4. **Enhanced Activity Classification**
   - Individual activity analysis per person
   - Gesture and posture recognition
   - Motion trajectory tracking
   - Attention direction analysis
   - Classify different types of classroom activities:
     - Highly engaged, moderately engaged, low engagement, disengaged
     - Sitting, standing, moving postures
     - Hand gestures, body movement, static behavior

5. **Comprehensive Analytics Dashboard**
   - Individual person analysis with detailed metrics
   - Interaction network visualizations
   - Object detection results and insights
   - Real-time visualization of trends over time
   - Comprehensive analytics and behavioral insights

## System Architecture

```
┌─────────────────┐    ┌──────────────────┐    ┌─────────────────┐
│   Video Files   │───▶│  Video Analyzer  │───▶│   Dashboard     │
│   (MP4, AVI)    │    │   (Python)       │    │   (Flask Web)   │
└─────────────────┘    └──────────────────┘    └─────────────────┘
                              │
                              ▼
                       ┌──────────────────┐
                       │  Analysis Data   │
                       │   (JSON Files)   │
                       └──────────────────┘
```

## Installation

### Prerequisites

- Python 3.8 or higher
- OpenCV with HOG descriptor support
- Web browser for dashboard access

### Setup

1. **Clone or download the project files**

2. **Install Python dependencies:**
   ```bash
   pip install -r requirements.txt
   ```

3. **Verify OpenCV installation:**
   ```python
   import cv2
   print(cv2.__version__)  # Should be 4.8.1.78 or compatible
   ```

## Usage

### 1. Enhanced Video Analysis

#### Analyze All Videos with Individual Person Tracking
```bash
python enhanced_video_analyser.py --video_dir Videos --output_dir analysis_output
```

#### Analyze a Single Video with Individual Analysis
```bash
python enhanced_video_analyser.py Videos/Lecture.mp4 --interval 5
```

#### Run Demo Analysis
```bash
python demo_enhanced_analyzer.py
```

#### Custom Analysis Parameters
```bash
python enhanced_video_analyser.py Videos/Activity.mp4 --interval 3 --output-dir results
```

### 2. Legacy Video Analysis (Basic)

#### Analyze All Videos in a Directory
```bash
python video_analyzer.py --video_dir Videos --output_dir analysis_output
```

#### Analyze a Single Video
```bash
python video_analyzer.py --single_video Videos/Lecture.mp4
```

### 2. Dashboard Access

#### Start the Web Dashboard
```bash
python dashboard.py
```

#### Access the Dashboard
Open your web browser and navigate to:
```
http://localhost:5000
```

### 3. Enhanced Dashboard Features

#### Overview Tab
- **Statistics Cards**: Total videos, average presence, engagement, duration
- **Activity Distribution**: Pie chart showing activity types
- **Video Comparison**: Bar chart comparing videos
- **Engagement vs Structure**: Scatter plot analysis

#### Engagement Analysis Tab
- **Engagement Trends**: Time-series chart of engagement levels
- **Engagement Distribution**: Histogram of engagement scores
- **Engagement Insights**: Key metrics and recommendations

#### Activity Classification Tab
- **Activity Timeline**: Timeline view of activity changes
- **Activity Distribution**: Pie chart of activity types
- **Activity Transitions**: Analysis of activity changes

#### Presence Tracking Tab
- **Presence Timeline**: Time-series chart of student presence
- **Presence Distribution**: Histogram of attendance patterns
- **Attendance Insights**: Key attendance metrics

#### Individual Analysis Tab (NEW)
- **Individual Engagement Chart**: Person-by-person engagement analysis
- **Individual Activity Rates**: Activity rates for each person
- **Individual Person Summary**: Detailed table with engagement, activity, interactions, and personality traits
- **Personality Analysis**: Consistency, activity preferences, and social behavior

#### Interactions Tab (NEW)
- **Interaction Network**: Visual network showing person-to-person interactions
- **Interaction Types Distribution**: Pie chart of interaction types (conversation, collaboration, conflict, isolation)
- **Interaction Insights**: Total interactions, average engagement, social dynamics analysis

#### Object Detection Tab (NEW)
- **Object Detection Chart**: Bar chart of detected objects by type
- **Object Types Distribution**: Detailed breakdown of detected objects
- **Object Detection Insights**: Detection quality, confidence scores, and object analysis

## Analysis Parameters

### Video Analysis Settings

- **Analysis Interval**: Time between frame analysis (default: 5 seconds)
- **Engagement Thresholds**:
  - High Engagement: > 0.7
  - Medium Engagement: 0.3 - 0.7
  - Low Engagement: < 0.3

### Activity Classification

The system classifies activities into the following categories:

1. **Structured Group Work**: High engagement, organized environment
2. **Lecture Presentation**: Medium-high engagement, structured setting
3. **Focused Individual**: Low people count, high engagement
4. **Low Engagement**: Low engagement scores
5. **Chaos/Unstructured**: High color variance, low engagement
6. **Empty**: No people detected
7. **Mixed Activity**: Combination of different patterns

## Output Files

### Analysis Results
- `analysis_[video_name].json`: Detailed analysis data for each video
- `combined_analysis.json`: Aggregated analysis across all videos
- `analysis_charts.png`: Visualization charts for individual videos
- `summary_dashboard.png`: Summary dashboard for individual videos
- `combined_analysis.png`: Combined analysis across all videos

### Dashboard Data
The dashboard automatically loads analysis results from the `analysis_output` directory.

## API Endpoints

The enhanced dashboard provides comprehensive REST API endpoints for programmatic access:

### Core Analysis Endpoints
- `GET /api/overview`: Overview statistics
- `GET /api/videos`: List of analyzed videos
- `GET /api/video/<video_name>`: Specific video details
- `GET /api/engagement-trends?video=<name>`: Engagement trends
- `GET /api/activity-analysis?video=<name>`: Activity analysis

### Individual Analysis Endpoints (NEW)
- `GET /api/individual-analysis?video=<name>`: Individual person analysis data
- `GET /api/interaction-analysis?video=<name>`: Person-to-person interaction data
- `GET /api/object-analysis?video=<name>`: Object detection analysis data

### Chart Endpoints
- `GET /api/charts/engagement?video=<name>`: Engagement charts
- `GET /api/charts/activity?video=<name>`: Activity charts
- `GET /api/charts/presence?video=<name>`: Presence charts
- `GET /api/charts/individual-engagement?video=<name>`: Individual engagement charts (NEW)
- `GET /api/charts/interaction-network?video=<name>`: Interaction network visualization (NEW)
- `GET /api/charts/object-detection?video=<name>`: Object detection charts (NEW)

## Customization

### Modifying Analysis Parameters

Edit `video_analyzer.py` to customize:

```python
# Change analysis interval
results = analyzer.analyze_video(interval_seconds=10)

# Modify engagement thresholds
if engagement_score > 0.8:  # Custom high engagement threshold
    return "high_engagement"
```

### Adding New Activity Types

Extend the `classify_activity` method in `VideoAnalyzer` class:

```python
def classify_activity(self, frame, people_count, engagement_score):
    # Add your custom classification logic
    if custom_condition:
        return "custom_activity_type"
```

### Dashboard Customization

Modify `templates/dashboard.html` and `static/js/dashboard.js` to customize the interface.

## Troubleshooting

### Common Issues

1. **OpenCV Installation Issues**
   ```bash
   pip uninstall opencv-python
   pip install opencv-python==4.8.1.78
   ```

2. **Video Format Not Supported**
   - Ensure videos are in MP4, AVI, MOV, or MKV format
   - Convert videos if necessary using FFmpeg

3. **Dashboard Not Loading**
   - Check if Flask is installed: `pip install Flask==2.3.3`
   - Verify port 5000 is not in use
   - Check firewall settings

4. **Analysis Errors**
   - Ensure video files are not corrupted
   - Check file permissions
   - Verify sufficient disk space for output files

### Performance Optimization

1. **Reduce Analysis Frequency**
   - Increase `interval_seconds` parameter for faster analysis
   - Use lower resolution videos for quicker processing

2. **Memory Management**
   - Process videos one at a time for large datasets
   - Clear analysis data periodically

## File Structure

```
CO2/
├── Videos/                          # Input video files
│   ├── Activity.mp4
│   ├── Activity2.mp4
│   ├── Choas.mp4
│   ├── Choas2.mp4
│   ├── Lecture.mp4
│   ├── Lecture1.mp4
│   ├── Lecture2.mp4
│   └── Lecture3.mp4
├── analysis_output/                 # Analysis results
│   ├── analysis_*_individual.json   # Individual person analysis
│   ├── analysis_*_comprehensive.json # Comprehensive analysis
│   ├── analysis_*_individual.png    # Individual analysis charts
│   ├── analysis_*_interactions.png  # Interaction network charts
│   ├── analysis_*_activities.png    # Activity distribution charts
│   ├── analysis_*_dashboard.png     # Comprehensive dashboard
│   ├── combined_analysis.json
│   └── *.png
├── templates/                       # Dashboard templates
│   └── dashboard.html               # Enhanced dashboard with new tabs
├── static/                         # Static assets
│   ├── css/
│   └── js/
│       └── dashboard.js            # Enhanced JavaScript with individual analysis
├── video_analyzer.py               # Legacy analysis script
├── enhanced_video_analyser.py      # Enhanced analysis with individual tracking
├── demo_enhanced_analyzer.py       # Demo script for enhanced features
├── dashboard.py                    # Enhanced web dashboard
├── requirements.txt                # Python dependencies
└── README.md                       # This file
```

## Contributing

To contribute to this project:

1. Fork the repository
2. Create a feature branch
3. Make your changes
4. Test thoroughly
5. Submit a pull request

## License

This project is designed for educational and research purposes. Please ensure compliance with local privacy laws and regulations when processing video data.

## Support

For technical support or questions:

1. Check the troubleshooting section
2. Review the API documentation
3. Examine the example analysis outputs
4. Contact the development team

## Future Enhancements

Planned features for future versions:

- Real-time video analysis
- Advanced machine learning models
- Mobile app interface
- Integration with learning management systems
- Advanced reporting and export features
- Multi-language support
- Cloud deployment options
