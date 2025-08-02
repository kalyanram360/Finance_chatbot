from ibm_watson import NaturalLanguageUnderstandingV1
from ibm_cloud_sdk_core.authenticators import IAMAuthenticator
from ibm_watson.natural_language_understanding_v1 import Features, KeywordsOptions, CategoriesOptions, ConceptsOptions
import os
from dotenv import load_dotenv

load_dotenv()

class IBMFinanceClassifier:
    def __init__(self):
        # IBM Watson NLU Configuration
        self.api_key = "_Tx2WKK4GC8B2VMd_CsP0cmQBY3593KPYn-7MM2KxPPd"
        self.service_url = "https://api.au-syd.natural-language-understanding.watson.cloud.ibm.com/instances/766276be-3941-48ac-819c-2a986230c244"
        
        # Initialize IBM Watson NLU
        authenticator = IAMAuthenticator(self.api_key)
        self.nlu = NaturalLanguageUnderstandingV1(
            version='2022-04-07',
            authenticator=authenticator
        )
        self.nlu.set_service_url(self.service_url)
        
        # Finance category keywords mapping
        self.category_keywords = {
            'tax': [
                'tax', 'deduction', 'section 80c', '80d', 'tax saving', 'income tax',
                'tds', 'tax return', 'exemption', 'hra', 'medical insurance',
                'tax planning', 'investment for tax', 'tax benefit', 'rebate'
            ],
            'investment': [
                'investment', 'mutual fund', 'stocks', 'shares', 'sip', 'portfolio',
                'equity', 'debt', 'bonds', 'market', 'returns', 'profit', 'loss',
                'trading', 'dividend', 'capital gains', 'risk', 'diversification'
            ],
            'savings': [
                'savings', 'budget', 'emergency fund', 'fixed deposit', 'fd',
                'recurring deposit', 'rd', 'savings account', 'bank', 'interest',
                'money management', 'financial planning', 'expense tracking',
                'monthly savings', 'goal', 'save money'
            ]
        }
    
    def classify_text(self, text: str) -> dict:
        """
        Classify text into savings, tax, or investment categories using IBM Watson NLU
        """
        try:
            # Analyze text with IBM Watson NLU
            response = self.nlu.analyze(
                text=text,
                features=Features(
                    keywords=KeywordsOptions(limit=10),
                    concepts=ConceptsOptions(limit=5),
                    categories=CategoriesOptions(limit=3)
                )
            ).get_result()
            
            # Extract keywords and concepts
            keywords = [kw['text'].lower() for kw in response.get('keywords', [])]
            concepts = [concept['text'].lower() for concept in response.get('concepts', [])]
            categories = [cat['label'] for cat in response.get('categories', [])]
            
            # Combine all extracted terms
            extracted_terms = keywords + concepts + [text.lower()]
            
            # Score each category based on keyword matches
            category_scores = {
                'tax': 0,
                'investment': 0,
                'savings': 0
            }
            
            for category, category_keywords in self.category_keywords.items():
                for term in extracted_terms:
                    for keyword in category_keywords:
                        if keyword in term:
                            category_scores[category] += 1
            
            # Determine the best category
            best_category = max(category_scores.items(), key=lambda x: x[1])
            confidence = best_category[1] / max(1, sum(category_scores.values()))
            
            # If no clear match, default to 'general'
            if confidence < 0.3:
                final_category = 'general'
                confidence = 0.5
            else:
                final_category = best_category[0]
            
            return {
                'category': final_category,
                'confidence': round(confidence, 2),
                'ibm_keywords': keywords[:5],  # Top 5 keywords
                'ibm_concepts': concepts[:3],  # Top 3 concepts
                'ibm_categories': categories[:2],  # Top 2 categories
                'category_scores': category_scores
            }
            
        except Exception as e:
            print(f"❌ IBM Watson NLU Error: {str(e)}")
            # Fallback to simple keyword matching
            return self._fallback_classification(text)
    
    def _fallback_classification(self, text: str) -> dict:
        """
        Fallback classification using simple keyword matching
        """
        text_lower = text.lower()
        category_scores = {
            'tax': 0,
            'investment': 0,
            'savings': 0
        }
        
        for category, keywords in self.category_keywords.items():
            for keyword in keywords:
                if keyword in text_lower:
                    category_scores[category] += 1
        
        best_category = max(category_scores.items(), key=lambda x: x[1])
        confidence = best_category[1] / max(1, sum(category_scores.values()))
        
        if confidence < 0.3:
            final_category = 'general'
            confidence = 0.5
        else:
            final_category = best_category[0]
        
        return {
            'category': final_category,
            'confidence': round(confidence, 2),
            'ibm_keywords': [],
            'ibm_concepts': [],
            'ibm_categories': [],
            'category_scores': category_scores,
            'fallback': True
        }

# Initialize global classifier instance
ibm_classifier = IBMFinanceClassifier()
