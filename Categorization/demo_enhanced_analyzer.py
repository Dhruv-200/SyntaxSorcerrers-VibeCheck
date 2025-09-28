#!/usr/bin/env python3
"""
Demo script for the Enhanced Video Analyzer with Individual Person Analysis
Demonstrates person-to-person interactions, object detection, and comprehensive analysis
"""

import os
import sys
from enhanced_video_analyser import EnhancedVideoAnalyzer

def main():
    """Run demo analysis on available videos"""
    print("=" * 60)
    print("Enhanced Video Analyzer Demo")
    print("Individual Person Analysis with Interactions & Object Detection")
    print("=" * 60)
    
    # Check if Videos directory exists
    videos_dir = "Videos"
    if not os.path.exists(videos_dir):
        print(f"Error: {videos_dir} directory not found!")
        print("Please ensure you have video files in the Videos/ directory")
        return
    
    # Get list of video files
    video_files = [f for f in os.listdir(videos_dir) if f.endswith(('.mp4', '.avi', '.mov', '.mkv'))]
    
    if not video_files:
        print(f"No video files found in {videos_dir}/ directory")
        return
    
    print(f"Found {len(video_files)} video files:")
    for i, video_file in enumerate(video_files, 1):
        print(f"  {i}. {video_file}")
    
    print("\n" + "=" * 60)
    print("Starting Enhanced Analysis...")
    print("=" * 60)
    
    # Analyze each video
    for video_file in video_files:
        video_path = os.path.join(videos_dir, video_file)
        print(f"\n🎥 Analyzing: {video_file}")
        print("-" * 40)
        
        try:
            # Create analyzer instance
            analyzer = EnhancedVideoAnalyzer(video_path)
            
            # Run comprehensive analysis
            results = analyzer.analyze_video(interval_seconds=3)  # Analyze every 3 seconds
            
            # Print summary
            if hasattr(analyzer, 'video_analysis'):
                print(f"✅ Analysis completed for {video_file}")
                print(f"   📊 Total People Detected: {analyzer.video_analysis.get('total_people', 0)}")
                print(f"   🤝 Total Interactions: {analyzer.video_analysis.get('total_interactions', 0)}")
                print(f"   📦 Total Objects: {analyzer.video_analysis.get('total_objects', 0)}")
                print(f"   💯 Average Engagement: {analyzer.video_analysis.get('average_engagement', 0):.2f}")
                
                # Print individual person analysis
                if analyzer.person_analysis:
                    print(f"\n   👥 Individual Person Analysis:")
                    for person_id, person_data in analyzer.person_analysis.items():
                        print(f"      {person_id}:")
                        print(f"        - Engagement: {person_data['average_engagement']:.2f}")
                        print(f"        - Activity Rate: {person_data['activity_rate']:.2f}")
                        print(f"        - Interactions: {person_data['interaction_count']}")
                        traits = person_data.get('personality_traits', {})
                        if traits:
                            print(f"        - Consistency: {traits.get('consistency', 'unknown')}")
                            print(f"        - Activity Preference: {traits.get('activity_preference', 'unknown')}")
                
                # Print interaction analysis
                if analyzer.interaction_analysis:
                    print(f"\n   🤝 Interaction Analysis:")
                    interaction_types = analyzer.video_analysis.get('interaction_types', {})
                    for interaction_type, count in interaction_types.items():
                        print(f"      - {interaction_type}: {count} interactions")
                
                # Print object detection results
                if analyzer.object_analysis:
                    print(f"\n   📦 Object Detection Results:")
                    object_types = {}
                    for obj in analyzer.object_analysis:
                        obj_type = obj['type']
                        object_types[obj_type] = object_types.get(obj_type, 0) + 1
                    
                    for obj_type, count in object_types.items():
                        print(f"      - {obj_type}: {count} detected")
            
            print(f"   📁 Results saved to: analysis_output/")
            
        except Exception as e:
            print(f"❌ Error analyzing {video_file}: {e}")
            import traceback
            traceback.print_exc()
    
    print("\n" + "=" * 60)
    print("Demo Analysis Complete!")
    print("=" * 60)
    print("\n📋 What was analyzed:")
    print("   ✅ Individual person identification and tracking")
    print("   ✅ Person-to-person interaction detection")
    print("   ✅ Object detection (faces, eyes, hands, etc.)")
    print("   ✅ Activity classification per person")
    print("   ✅ Engagement scoring and personality traits")
    print("   ✅ Comprehensive visualizations")
    print("   ✅ Interactive dashboard with individual analysis")
    
    print("\n🌐 To view the enhanced dashboard:")
    print("   1. Run: python dashboard.py")
    print("   2. Open: http://localhost:5000")
    print("   3. Navigate to 'Individual Analysis' tab")
    print("   4. Explore 'Interactions' and 'Object Detection' tabs")
    
    print("\n📊 Generated Files:")
    print("   - Individual person analysis JSON files")
    print("   - Comprehensive analysis with interactions")
    print("   - Detailed visualizations (PNG files)")
    print("   - Interactive dashboard with new features")

if __name__ == "__main__":
    main()
