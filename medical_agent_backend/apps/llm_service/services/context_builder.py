"""
Context Builder - Assembles medical context for LLM report generation
"""

from typing import Dict, Optional, Any
import logging

logger = logging.getLogger(__name__)


class ContextBuilder:
    """
    Builds optimized medical context for LLM report generation
    """
    
    def __init__(self, max_tokens: int = 8000):
        """
        Initialize context builder
        
        Args:
            max_tokens: Maximum token budget for context
        """
        self.max_tokens = max_tokens
        logger.info(f"ContextBuilder initialized with max_tokens={max_tokens}")
    
    def build_medical_context(
        self,
        vision_results: Dict[str, Any],
        rag_results: Dict[str, Any],
        patient_info: Optional[Dict[str, Any]] = None
    ) -> str:
        """
        Build comprehensive medical context from vision AI and RAG results
        
        Args:
            vision_results: Results from HybridVisionSystem.analyze()
            rag_results: Results from DocumentRetriever.retrieve()
            patient_info: Optional patient metadata
            
        Returns:
            Formatted context string for LLM
        """
        sections = []
        
        # 1. PATIENT INFORMATION
        patient_section = self._build_patient_section(vision_results, patient_info)
        sections.append(patient_section)
        
        # 2. VISION AI ANALYSIS
        vision_section = self._build_vision_section(vision_results)
        sections.append(vision_section)
        
        # 3. QUANTITATIVE FEATURES
        features_section = self._build_features_section(vision_results)
        sections.append(features_section)
        
        # 4. CLINICAL GUIDELINES (RAG)
        guidelines_section = self._build_guidelines_section(rag_results)
        sections.append(guidelines_section)
        
        # 5. INSTRUCTIONS (pass vision_results to include risk score in instructions)
        instructions_section = self._build_instructions_section(vision_results)
        sections.append(instructions_section)
        
        # Assemble context
        context = "\n\n".join(sections)
        
        # Check token budget and truncate if necessary
        estimated_tokens = len(context) // 4  # Rough estimate
        if estimated_tokens > self.max_tokens:
            logger.warning(f"Context exceeds token budget ({estimated_tokens} > {self.max_tokens}), truncating guidelines")
            context = self._truncate_context(sections, self.max_tokens)
        
        return context
    
    def _build_patient_section(
        self,
        vision_results: Dict[str, Any],
        patient_info: Optional[Dict[str, Any]]
    ) -> str:
        """Build patient information section"""
        metadata = vision_results.get('metadata', {})
        patient_id = metadata.get('patient_id', 'Unknown')
        study_date = metadata.get('study_date', 'Unknown')
        modality = metadata.get('modality', 'CT')
        
        if patient_info:
            patient_id = patient_info.get('patient_id', patient_id)
            study_date = patient_info.get('study_date', study_date)
        
        return f"""**PATIENT INFORMATION:**

Patient ID: {patient_id}
Study Date: {study_date}
Modality: {modality}"""
    
    def _build_vision_section(self, vision_results: Dict[str, Any]) -> str:
        """Build vision AI analysis section"""
        classification = vision_results.get('classification', {})
        segmentation = vision_results.get('segmentation', {})
        
        # CRITICAL: risk_score, risk_level, urgency are at ROOT level, not in 'risk' key
        # vision_analyzer.analyze() returns: risk_score, risk_level, urgency at root level
        risk_score = vision_results.get('risk_score', 0)
        risk_level = vision_results.get('risk_level', 'UNKNOWN')
        urgency = vision_results.get('urgency', 'UNKNOWN')
        
        # Ensure score doesn't exceed 7 (safety check)
        risk_score = min(int(risk_score), 7)
        
        # Use urgency if available, otherwise use risk_level
        display_level = urgency if urgency != 'UNKNOWN' else risk_level
        
        top_pathology = classification.get('top_pathology', 'Unknown')
        top_confidence = classification.get('top_confidence', 0.0)
        num_nodules = segmentation.get('num_nodules', 0)
        affected_area = segmentation.get('nodule_percentage', 0.0)
        
        # Log the risk assessment being sent to LLM
        logger.info(f"[CONTEXT BUILDER] Risk assessment for LLM: score={risk_score}/7, level={display_level}, urgency={urgency}")
        
        return f"""**VISION AI ANALYSIS:**

Primary Finding: {top_pathology} (confidence: {top_confidence:.1%})
Nodules Detected: {num_nodules} regions
Affected Area: {affected_area:.2f}% of lung field
Risk Score: {risk_score}/7
Risk Level: {display_level}
Urgency: {urgency}

IMPORTANT: The risk score is {risk_score}/7 (not 0/7). You MUST use this exact score in your report."""
    
    def _build_features_section(self, vision_results: Dict[str, Any]) -> str:
        """Build quantitative features section"""
        optimization = vision_results.get('optimization', {})
        feature_stats = vision_results.get('feature_stats', {})
        
        variance_retained = optimization.get('variance_retained', 0.0)
        feature_norm = feature_stats.get('fused_norm', 0.0)
        processing_time = vision_results.get('processing_time', 0.0)
        
        return f"""**QUANTITATIVE FEATURES:**

Feature Vector: 768-dimensional optimized representation
Variance Retained: {variance_retained:.2f}%
Feature Norm: {feature_norm:.4f}
Processing Time: {processing_time:.2f}s"""
    
    def _build_guidelines_section(self, rag_results: Dict[str, Any]) -> str:
        """Build clinical guidelines section from RAG"""
        # Try multiple formats for documents
        documents = rag_results.get('results', []) or rag_results.get('documents', {}).get('results', [])
        num_docs = len(documents)
        
        if num_docs == 0:
            return """**CLINICAL GUIDELINES:**
        
No specific guidelines retrieved. Use general radiology best practices."""
        
        guidelines_text = f"""**CLINICAL GUIDELINES:**
        
Retrieved {num_docs} relevant guideline document(s):
        
"""
        
        for i, doc in enumerate(documents[:3], 1):  # Limit to 3 docs
            # Extract content (the actual text)
            content = doc.get('content', '') or doc.get('text', '') or doc.get('document', '')
            
            # Extract source (just filename, not full path)
            source = doc.get('source', '') or doc.get('filename', '')
            if not source:
                metadata = doc.get('metadata', {})
                source = metadata.get('source', metadata.get('filename', 'Unknown'))
            
            # Clean source to just filename
            if '/' in source or '\\' in source:
                from pathlib import Path
                source = Path(source).name
            
            # Extract similarity score
            similarity = doc.get('similarity', doc.get('score', 0.0))
            
            # Truncate content if too long
            max_content_length = 800
            if len(content) > max_content_length:
                content = content[:max_content_length] + "..."
            
            guidelines_text += f"""[{i}] Source: {source}
Similarity: {similarity:.3f}
Content: {content}

"""
        
        return guidelines_text.strip()
    
    def _build_instructions_section(self, vision_results: Dict[str, Any] = None) -> str:
        """Build instructions section"""
        # Extract risk score from vision_results if provided
        risk_score_instruction = ""
        if vision_results:
            risk_score = vision_results.get('risk_score', 0)
            risk_score = min(int(risk_score), 7)  # Ensure limit
            urgency = vision_results.get('urgency', 'UNKNOWN')
            risk_level = vision_results.get('risk_level', 'UNKNOWN')
            
            risk_score_instruction = f"""

CRITICAL INSTRUCTIONS - RISK SCORE:
- The risk score calculated from the analysis is {risk_score}/7 (NOT 0/7)
- The risk level is {risk_level}
- The urgency level is {urgency}
- You MUST use the exact risk score {risk_score}/7 in your report
- DO NOT write "0/7" or any other score - use {risk_score}/7
- In the RISK STRATIFICATION section, explicitly state: "Risk Score: {risk_score}/7"
"""
        
        base_instructions = """**INSTRUCTIONS:**

Generate a comprehensive medical report with the following sections:

1. CLINICAL FINDINGS: Describe the imaging findings in detail, including location, size, characteristics of detected anomalies.

2. IMPRESSION: Provide your overall interpretation of the findings, using appropriate medical terminology.

3. RISK STRATIFICATION: Assess the clinical significance and urgency based on the risk score and findings.

4. DIFFERENTIAL DIAGNOSIS: List possible diagnoses that could explain the findings, ordered by likelihood.

5. RECOMMENDATIONS: Provide specific, actionable recommendations for follow-up, additional imaging, or clinical correlation.

IMPORTANT:
- Use CAPS for section titles (no markdown ##)
- Use bullet points for clarity in recommendations
- Never make definitive diagnoses (use "consistent with", "suggestive of", "findings raise concern for")
- Always recommend clinical correlation
- Prioritize urgent findings"""
        
        return base_instructions + risk_score_instruction
    
    def _truncate_context(self, sections: list, max_tokens: int) -> str:
        """
        Truncate context to fit token budget
        Prioritizes keeping patient info, vision analysis, and instructions
        """
        # Estimate tokens per section
        section_tokens = [len(s) // 4 for s in sections]
        
        # Keep first 3 sections (patient, vision, features) and instructions (last)
        # Truncate guidelines (section 3, index 3)
        essential_sections = sections[:3] + [sections[-1]]  # Patient, Vision, Features, Instructions
        
        # Try to include partial guidelines
        guidelines = sections[3] if len(sections) > 3 else ""
        available_tokens = max_tokens - sum(len(s) // 4 for s in essential_sections)
        
        if available_tokens > 0 and guidelines:
            # Truncate guidelines to fit
            max_guidelines_chars = available_tokens * 4
            if len(guidelines) > max_guidelines_chars:
                guidelines = guidelines[:max_guidelines_chars] + "\n\n[Guidelines truncated due to token limit]"
            essential_sections.insert(3, guidelines)
        
        return "\n\n".join(essential_sections)




