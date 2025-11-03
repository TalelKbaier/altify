import requests
from django.conf import settings


class DPClient:
    """Client pour l'API DP - adapté pour Django"""
    LOGIN_URL = "https://dp.localetmoi.fr/localfr-api/generate-user-token"
    PARTNER_URL = "https://api.local.fr/api/partners?customerCode={code}&properties[]=id"
    DETAILS_URL = "https://api.local.fr{partner_id}"
    COMPANY_URL = "https://dp.localetmoi.fr/api/salesforce/account/{code}"

    def __init__(self):
        self.token = None

    def login(self):
        """Authentification à l'API DP"""
        username = getattr(settings, 'DP_USERNAME', '')
        password = getattr(settings, 'DP_PASSWORD', '')
        
        if not username or not password:
            return False, "DP credentials not configured"

        creds = {"username": username, "password": password}

        try:
            r = requests.post(self.LOGIN_URL, json=creds, timeout=10)
            r.raise_for_status()
            self.token = r.json().get("access_token")
            return bool(self.token), "Login successful" if self.token else "No token received"
        except requests.RequestException as e:
            return False, f"Login failed: {str(e)}"

    def get_headers(self):
        """Retourne les headers d'autorisation"""
        return {"Authorization": f"Bearer {self.token}"}

    def get_info(self, code):
        """Récupère les informations d'une entreprise par son code Sage"""
        if not self.token:
            login_success, login_message = self.login()
            if not login_success:
                return False, login_message

        try:
            # Récupérer l'ID du partenaire
            r = requests.get(
                self.PARTNER_URL.format(code=code), 
                headers=self.get_headers(), 
                timeout=10
            )
            r.raise_for_status()
            partners = r.json().get("hydra:member", [])
            
            if not partners:
                return False, f"Aucun partenaire trouvé pour le code {code}"
            
            partner_id = partners[0].get("@id")
            if not partner_id:
                return False, "ID partenaire non trouvé"

            # Récupérer les détails du partenaire
            r = requests.get(
                self.DETAILS_URL.format(partner_id=partner_id), 
                headers=self.get_headers(), 
                timeout=10
            )
            r.raise_for_status()
            data = r.json()
            
            main_locality = data.get("mainLocality", "")
            
            # Traiter les mots-clés SEO
            seo_keywords = ""
            sites = data.get("sites", [])
            if sites and sites[0].get("seoKeywords"):
                seo_keywords_list = sites[0].get("seoKeywords", [])
                seo_keywords = " , ".join(seo_keywords_list[:5])

            company_code = data.get("company")
            if not company_code:
                return False, "Code entreprise non trouvé"

            # Récupérer les infos de l'entreprise
            headers = {
                **self.get_headers(),
                "Accept": "application/json",
                "Content-Type": "application/json"
            }
            r = requests.get(
                self.COMPANY_URL.format(code=company_code), 
                headers=headers, 
                timeout=10
            )
            r.raise_for_status()
            company = r.json()
            
            return True, {
                "name": company.get("Name", ""),
                "mainLocality": main_locality,
                "industry": company.get("Industry", ""),
                "Libell_code_APE__c": company.get("Libell_code_APE__c", ""),
                "seoKeywords": seo_keywords,
                "billingCity": company.get("BillingCity", "")
            }

        except requests.RequestException as e:
            return False, f"Erreur réseau: {str(e)}"
        except (KeyError, IndexError) as e:
            return False, f"Erreur de format de données: {str(e)}"
        except Exception as e:
            return False, f"Erreur inattendue: {str(e)}"