"""
Test command for LLM Agent + Chatbot
"""

import os
from django.core.management.base import BaseCommand
from apps.llm_service.services.medical_agent import MedicalAgent
from apps.llm_service.services.report_chatbot import ReportChatbot


class Command(BaseCommand):
    """Test LLM Agent + Chatbot"""
    
    help = 'Test LLM Agent + Chatbot'
    
    def handle(self, *args, **options):
        """Execute test command"""
        self.stdout.write("\n" + "="*80)
        self.stdout.write(self.style.SUCCESS("MEDICAL LLM AGENT + CHATBOT TEST"))
        self.stdout.write("="*80)
        
        # Test file path
        test_file = "medical_agent_backend/sample_images/patient001.dcm"
        
        if not os.path.exists(test_file):
            self.stdout.write(self.style.ERROR(f"\nTest file not found: {test_file}"))
            return
        
        # Test rapport
        self.stdout.write("\n" + "="*80)
        self.stdout.write(self.style.SUCCESS("PART 1: GENERATING REPORT"))
        self.stdout.write("="*80)
        
        try:
            agent = MedicalAgent(llm_provider="claude")
            result = agent.analyze_dicom(test_file)
            
            if 'error' in result:
                self.stdout.write(self.style.ERROR(f"\nError: {result['error']}"))
                return
            
            vision = result['vision_analysis']
            classification = vision.get('classification', {})
            risk = vision.get('risk', {})
            
            self.stdout.write(f"\nVISION ANALYSIS:")
            self.stdout.write(f"  Pathology: {classification.get('top_pathology', 'Unknown')}")
            self.stdout.write(f"  Confidence: {classification.get('top_confidence', 0.0):.1%}")
            self.stdout.write(f"  Risk Level: {risk.get('level', 'UNKNOWN')} ({risk.get('score', 0)}/7)")
            
            self.stdout.write(f"\n" + "-"*80)
            self.stdout.write(self.style.SUCCESS("MEDICAL REPORT:"))
            self.stdout.write("-"*80)
            self.stdout.write(result['medical_report'])
            
            self.stdout.write(f"\n" + "-"*80)
            self.stdout.write(self.style.SUCCESS(f"RECOMMENDATIONS ({result['urgency']}): {len(result['recommendations'])} items"))
            self.stdout.write("-"*80)
            for i, rec in enumerate(result['recommendations'], 1):
                self.stdout.write(f"  {i}. {rec}")
            
        except Exception as e:
            self.stdout.write(self.style.ERROR(f"\nError generating report: {e}"))
            import traceback
            self.stdout.write(traceback.format_exc())
            return
        
        # Test chatbot
        self.stdout.write(f"\n" + "="*80)
        self.stdout.write(self.style.SUCCESS("PART 2: TESTING CHATBOT"))
        self.stdout.write("="*80)
        
        try:
            chatbot = ReportChatbot(llm_provider="claude")
            questions = [
                "Why is the risk level HIGH?",
                "What tests do you recommend?",
                "Explain the pathology simply"
            ]
            
            history = []
            for q in questions:
                self.stdout.write(f"\n" + "-"*80)
                self.stdout.write(self.style.WARNING(f"User: {q}"))
                self.stdout.write("-"*80)
                
                resp = chatbot.chat(q, result, history)
                self.stdout.write(self.style.SUCCESS(f"Assistant: {resp}"))
                
                history.append({'role': 'user', 'content': q})
                history.append({'role': 'assistant', 'content': resp})
            
        except Exception as e:
            self.stdout.write(self.style.ERROR(f"\nError in chatbot: {e}"))
            import traceback
            self.stdout.write(traceback.format_exc())
            return
        
        self.stdout.write(f"\n" + "="*80)
        self.stdout.write(self.style.SUCCESS("TEST COMPLETE"))
        self.stdout.write("="*80 + "\n")

