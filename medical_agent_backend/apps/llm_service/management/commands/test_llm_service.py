"""
Django management command to test LLM Service
Tests: LLM Client, Medical Agent, Report Chatbot
"""

import os
import time
from django.core.management.base import BaseCommand
from django.conf import settings


class Command(BaseCommand):
    help = 'Test LLM Service: Medical Agent + Chatbot'

    def add_arguments(self, parser):
        parser.add_argument(
            '--dicom',
            type=str,
            default='medical_agent_backend/sample_images/patient001.dcm',
            help='Path to DICOM file for testing'
        )

    def handle(self, *args, **options):
        dicom_path = options['dicom']
        
        self.stdout.write("\n" + "="*80)
        self.stdout.write(self.style.SUCCESS("🧪 LLM SERVICE - COMPLETE TEST SUITE"))
        self.stdout.write("="*80)
        
        # TEST 1: Verify API key
        self.test_api_key()
        
        # TEST 2: LLM Client initialization
        self.test_llm_client()
        
        # TEST 3: Simple generation
        self.test_simple_generation()
        
        # TEST 4: Medical Agent (full pipeline)
        self.test_medical_agent(dicom_path)
        
        # TEST 5: Chatbot
        self.test_chatbot()
        
        self.stdout.write("\n" + "="*80)
        self.stdout.write(self.style.SUCCESS("✅ ALL TESTS COMPLETED"))
        self.stdout.write("="*80 + "\n")

    def test_api_key(self):
        """Test 1: Verify API key is loaded"""
        self.stdout.write("\n" + "="*80)
        self.stdout.write(self.style.WARNING("TEST 1: API KEY VERIFICATION"))
        self.stdout.write("="*80)
        
        try:
            api_key = getattr(settings, 'ANTHROPIC_API_KEY', None)
            if api_key:
                self.stdout.write(self.style.SUCCESS(f"✅ API Key loaded: {api_key[:30]}..."))
            else:
                self.stdout.write(self.style.ERROR("❌ API Key NOT FOUND"))
                raise ValueError("ANTHROPIC_API_KEY not found in settings")
        except Exception as e:
            self.stdout.write(self.style.ERROR(f"❌ Error: {e}"))
            raise

    def test_llm_client(self):
        """Test 2: LLM Client initialization"""
        self.stdout.write("\n" + "="*80)
        self.stdout.write(self.style.WARNING("TEST 2: LLM CLIENT INITIALIZATION"))
        self.stdout.write("="*80)
        
        try:
            from apps.llm_service.services.llm_client import LLMClient
            
            start = time.time()
            client = LLMClient.create("claude")
            elapsed = time.time() - start
            
            self.stdout.write(self.style.SUCCESS(f"✅ LLM Client initialized ({elapsed:.2f}s)"))
            return client
        except Exception as e:
            self.stdout.write(self.style.ERROR(f"❌ Error: {e}"))
            raise

    def test_simple_generation(self):
        """Test 3: Simple text generation"""
        self.stdout.write("\n" + "="*80)
        self.stdout.write(self.style.WARNING("TEST 3: SIMPLE TEXT GENERATION"))
        self.stdout.write("="*80)
        
        try:
            from apps.llm_service.services.llm_client import LLMClient
            client = LLMClient.create("claude")
            
            start = time.time()
            response = client.generate(
                prompt="Say 'Hello, I am Claude and I work correctly!' in one sentence.",
                system_prompt="You are a helpful assistant.",
                max_tokens=50,
                temperature=0.3
            )
            elapsed = time.time() - start
            
            self.stdout.write(self.style.SUCCESS(f"✅ Response received ({elapsed:.2f}s)"))
            self.stdout.write(f"   Response: {response}")
        except Exception as e:
            self.stdout.write(self.style.ERROR(f"❌ Error: {e}"))
            raise

    def test_medical_agent(self, dicom_path):
        """Test 4: Medical Agent (full pipeline)"""
        self.stdout.write("\n" + "="*80)
        self.stdout.write(self.style.WARNING("TEST 4: MEDICAL AGENT - FULL PIPELINE"))
        self.stdout.write("="*80)
        
        if not os.path.exists(dicom_path):
            self.stdout.write(self.style.ERROR(f"❌ DICOM file not found: {dicom_path}"))
            return None
        
        try:
            from apps.llm_service.services.medical_agent import MedicalAgent
            
            self.stdout.write(f"\n📁 DICOM file: {dicom_path}")
            self.stdout.write("⏳ Analyzing (may take 15-30 seconds)...\n")
            
            agent = MedicalAgent(llm_provider="claude")
            
            start = time.time()
            result = agent.analyze_dicom(dicom_path)
            elapsed = time.time() - start
            
            self.stdout.write(self.style.SUCCESS(f"\n✅ Analysis completed ({elapsed:.2f}s)"))
            
            # Display results
            self.stdout.write("\n" + "-"*80)
            self.stdout.write(self.style.HTTP_INFO("📊 VISION AI RESULTS:"))
            self.stdout.write("-"*80)
            vision = result['vision_analysis']
            
            # Extract nested fields with fallbacks
            metadata = vision.get('metadata', {})
            classification = vision.get('classification', {})
            segmentation = vision.get('segmentation', {})
            risk = vision.get('risk', {})
            
            patient_id = metadata.get('patient_id', 'Unknown')
            top_pathology = classification.get('top_pathology', 'Unknown')
            top_confidence = classification.get('top_confidence', 0.0)
            num_nodules = segmentation.get('num_nodules', 0)
            nodule_percentage = segmentation.get('nodule_percentage', 0.0)
            risk_score = vision.get('risk_score', risk.get('risk_score', 0))
            risk_level = risk.get('risk_level', 'UNKNOWN')
            
            self.stdout.write(f"Patient ID: {patient_id}")
            self.stdout.write(f"Pathology: {top_pathology}")
            self.stdout.write(f"Confidence: {top_confidence:.1%}")
            self.stdout.write(f"Anomalies: {num_nodules} regions")
            self.stdout.write(f"Affected Area: {nodule_percentage:.1%}")
            self.stdout.write(f"Risk: {risk_level} ({risk_score}/7)")
            
            self.stdout.write("\n" + "-"*80)
            self.stdout.write(self.style.HTTP_INFO("📚 RAG CONTEXT:"))
            self.stdout.write("-"*80)
            rag = result['rag_context']
            self.stdout.write(f"Documents retrieved: {rag.get('num_docs', 0)}")
            self.stdout.write(f"Query: {rag.get('query', 'N/A')}")
            
            self.stdout.write("\n" + "-"*80)
            self.stdout.write(self.style.HTTP_INFO("📄 MEDICAL REPORT (first 500 chars):"))
            self.stdout.write("-"*80)
            self.stdout.write(result['medical_report'][:500] + "...")
            
            self.stdout.write("\n" + "-"*80)
            self.stdout.write(self.style.HTTP_INFO(f"✅ RECOMMENDATIONS ({result['urgency']}):"))
            self.stdout.write("-"*80)
            for i, rec in enumerate(result['recommendations'][:5], 1):
                self.stdout.write(f"{i}. {rec}")
            
            return result
            
        except Exception as e:
            self.stdout.write(self.style.ERROR(f"❌ Error: {e}"))
            import traceback
            traceback.print_exc()
            return None

    def test_chatbot(self):
        """Test 5: Chatbot conversational"""
        self.stdout.write("\n" + "="*80)
        self.stdout.write(self.style.WARNING("TEST 5: CHATBOT CONVERSATIONAL"))
        self.stdout.write("="*80)
        
        # First generate a report
        dicom_path = 'medical_agent_backend/sample_images/patient001.dcm'
        if not os.path.exists(dicom_path):
            self.stdout.write(self.style.ERROR("❌ Cannot test chatbot: no report available"))
            return
        
        try:
            from apps.llm_service.services.medical_agent import MedicalAgent
            from apps.llm_service.services.report_chatbot import ReportChatbot
            
            # Generate report
            self.stdout.write("\n⏳ Generating report for chatbot test...")
            agent = MedicalAgent(llm_provider="claude")
            result = agent.analyze_dicom(dicom_path)
            
            # Test chatbot
            chatbot = ReportChatbot(llm_provider="claude")
            self.stdout.write(self.style.SUCCESS("✅ Chatbot initialized"))
            
            questions = [
                "Why is the risk level HIGH?",
                "What tests do you recommend?",
                "Explain the pathology in simple terms"
            ]
            
            conversation_history = []
            
            for i, question in enumerate(questions, 1):
                self.stdout.write("\n" + "-"*80)
                self.stdout.write(self.style.HTTP_INFO(f"Question {i}: {question}"))
                self.stdout.write("-"*80)
                
                start = time.time()
                response = chatbot.chat(
                    user_message=question,
                    report_context=result,
                    conversation_history=conversation_history
                )
                elapsed = time.time() - start
                
                self.stdout.write(f"Response ({elapsed:.2f}s):")
                self.stdout.write(response)
                
                # Update history
                conversation_history.append({'role': 'user', 'content': question})
                conversation_history.append({'role': 'assistant', 'content': response})
            
            self.stdout.write(self.style.SUCCESS(f"\n✅ {len(questions)} questions answered successfully"))
            
        except Exception as e:
            self.stdout.write(self.style.ERROR(f"❌ Error: {e}"))
            import traceback
            traceback.print_exc()

