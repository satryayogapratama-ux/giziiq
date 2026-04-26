"""
School Registry - DAPODIK Integration with Synthetic Student Generation
Search Indonesian schools via public API, auto-assign AKG groups, generate realistic student data
"""

import requests
import json
import os
import random
from datetime import datetime, date, timedelta
from typing import List, Dict, Optional


class SchoolRegistry:
    """
    Search schools from DAPODIK (Data Pokok Pendidikan - official Kemendikbud database)
    Generate realistic synthetic student data based on school profile
    Auto-assign AKG groups to students
    """
    
    # Public API for Indonesian schools
    DAPODIK_API_URL = "https://api-sekolah-indonesia.vercel.app/sekolah"
    
    # Age range to AKG group mapping
    AGE_TO_GROUP = [
        (2, 5, "paud_tk"),        # 2-5 years
        (6, 8, "sd_1_3"),         # 6-8 years (SD class 1-3)
        (9, 11, "sd_4_6"),        # 9-11 years (SD class 4-6)
        (12, 14, "smp"),          # 12-14 years
        (15, 17, "sma"),          # 15-17 years
    ]
    
    # Realistic class size distributions
    CLASS_SIZE_ESTIMATES = {
        "paud": {"students": 40, "classes": 2, "per_class": 20},
        "sd": {"students": 320, "classes": 6, "per_class": 53, "distribution": [20, 40, 50, 60, 80, 70]},
        "smp": {"students": 180, "classes": 3, "per_class": 60},
        "sma": {"students": 100, "classes": 2, "per_class": 50},
    }
    
    # Indonesian names for synthetic generation
    FIRST_NAMES = [
        "Budi", "Ahmad", "Siti", "Muhammad", "Dewi", "Rudi", "Ani", "Hendra",
        "Ratna", "Bambang", "Maya", "Kurniawan", "Dina", "Fahmi", "Gisel",
        "Hadi", "Jati", "Kirana", "Lucia", "Mandra", "Nani", "Eka", "Fajar",
        "Gita", "Halim", "Indah", "Joko", "Kalimah", "Lucia", "Marisa",
        "Nanda", "Oka", "Putri", "Quelza", "Rini", "Safa", "Tami", "Usman"
    ]
    
    LAST_NAMES = [
        "Santoso", "Kurniawan", "Wijaya", "Kusuma", "Hermawan", "Gunawan",
        "Sari", "Irawan", "Puspita", "Hidayat", "Candra", "Pratiwi", "Saputra",
        "Daraswati", "Suryani", "Rahman", "Harahap", "Mahendra", "Handoko",
        "Setiawan", "Wibowo", "Yudhanto", "Zainudin"
    ]
    
    def __init__(self):
        self.school_data = None
        self.students = []
        self.registry_file = None
    
    def search_school(self, school_name: str) -> Optional[Dict]:
        """
        Search school from DAPODIK API
        
        Input: school_name (e.g., "SDN Sudirman 01 Jakarta")
        Returns: dict with school data or None if not found
        """
        try:
            print(f"Searching DAPODIK for: {school_name}...")
            
            # Query API
            params = {"keyword": school_name}
            response = requests.get(
                self.DAPODIK_API_URL,
                params=params,
                timeout=10
            )
            
            if response.status_code != 200:
                print(f"API error: {response.status_code}")
                return None
            
            data = response.json()
            
            # API returns {"dataSekolah": [...]}
            schools = data.get("dataSekolah", [])
            
            if not schools:
                print(f"Sekolah '{school_name}' tidak ditemukan di DAPODIK")
                return None
            
            # Return first match
            school = schools[0]
            
            school_info = {
                "npsn": school.get("npsn", ""),
                "name": school.get("nama", ""),
                "address": school.get("alamat", ""),
                "city": school.get("kabupaten", ""),
                "province": school.get("provinsi", ""),
                "level": self._detect_school_level(school.get("nama", "")),
                "type": school.get("bentuk", ""),
                "raw_data": school
            }
            
            self.school_data = school_info
            self.registry_file = f"/root/.openclaw/workspace/giziiq/registry_{school_info['npsn']}.json"
            
            return school_info
        
        except requests.exceptions.Timeout:
            print("API timeout - using fallback mock data")
            return self._create_mock_school_data(school_name)
        except requests.exceptions.ConnectionError:
            print("No internet connection - using fallback mock data")
            return self._create_mock_school_data(school_name)
        except Exception as e:
            print(f"Error searching school: {e}")
            return None
    
    def _detect_school_level(self, school_name: str) -> str:
        """Detect school level from name"""
        name_lower = school_name.lower()
        
        if "sma" in name_lower or "smak" in name_lower:
            return "sma"
        elif "smp" in name_lower:
            return "smp"
        elif "sd" in name_lower or "sekolah dasar" in name_lower:
            return "sd"
        elif "paud" in name_lower or "tk" in name_lower:
            return "paud"
        else:
            return "sd"  # default
    
    def _create_mock_school_data(self, school_name: str) -> Dict:
        """Create realistic mock school data when API unavailable"""
        try:
            npsn = f"{random.randint(10000, 99999)}"
            level = self._detect_school_level(school_name)
            
            school_info = {
                "npsn": npsn,
                "name": school_name,
                "address": "Jalan Pendidikan No. 123",
                "city": "Jakarta",
                "province": "DKI Jakarta",
                "level": level,
                "type": "Negeri",
                "is_mock": True,
                "mock_note": "Generated when DAPODIK API unavailable"
            }
            
            self.school_data = school_info
            self.registry_file = f"/root/.openclaw/workspace/giziiq/registry_{npsn}.json"
            
            return school_info
        except Exception as e:
            print(f"Error creating mock data: {e}")
            return None
    
    def generate_synthetic_students(self, num_students: Optional[int] = None) -> List[Dict]:
        """
        Generate realistic synthetic student data based on school profile
        
        Input: 
            - school_data (must call search_school first)
            - num_students: override default estimate
        
        Returns: list of student dicts with auto-assigned AKG groups
        """
        try:
            if not self.school_data:
                raise ValueError("School not found. Call search_school() first.")
            
            level = self.school_data.get("level", "sd")
            
            # Get size estimate
            if level not in self.CLASS_SIZE_ESTIMATES:
                level = "sd"
            
            estimate = self.CLASS_SIZE_ESTIMATES[level]
            total_students = num_students or estimate["students"]
            
            students = []
            student_id_counter = 1
            
            # Generate students based on school level
            if level == "sd":
                students = self._generate_sd_students(total_students, student_id_counter)
            elif level == "smp":
                students = self._generate_smp_students(total_students, student_id_counter)
            elif level == "sma":
                students = self._generate_sma_students(total_students, student_id_counter)
            elif level == "paud":
                students = self._generate_paud_students(total_students, student_id_counter)
            
            self.students = students
            return students
        except Exception as e:
            print(f"Error generating students: {e}")
            return []
    
    def _generate_sd_students(self, total_students: int, start_id: int) -> List[Dict]:
        """Generate SD (grades 1-6) students"""
        try:
            students = []
            students_per_class = total_students // 6
            
            # Birth years for SD grades
            birth_years = [
                (2018, 6, "SD1"),  # Grade 1: age 6-7
                (2017, 6, "SD2"),  # Grade 2: age 7-8
                (2016, 6, "SD3"),  # Grade 3: age 8-9
                (2015, 6, "SD4"),  # Grade 4: age 9-10
                (2014, 6, "SD5"),  # Grade 5: age 10-11
                (2013, 6, "SD6"),  # Grade 6: age 11-12
            ]
            
            student_id = start_id
            for birth_year, num_classes, class_name in birth_years:
                for _ in range(students_per_class):
                    # Random birth date in that year
                    month = random.randint(1, 12)
                    day = random.randint(1, 28)
                    dob = f"{birth_year}-{month:02d}-{day:02d}"
                    
                    name = f"{random.choice(self.FIRST_NAMES)} {random.choice(self.LAST_NAMES)}"
                    
                    age_years = self._calc_age_years(dob)
                    akg_group = self._age_to_akg_group(age_years)
                    
                    student = {
                        "name": name,
                        "student_id": f"{self.school_data['npsn']}{student_id:05d}",
                        "class_level": class_name,
                        "dob": dob,
                        "age_years": age_years,
                        "akg_group": akg_group,
                    }
                    
                    students.append(student)
                    student_id += 1
            
            return students
        except Exception as e:
            print(f"Error generating SD students: {e}")
            return []
    
    def _generate_smp_students(self, total_students: int, start_id: int) -> List[Dict]:
        """Generate SMP (grades 7-9) students"""
        try:
            students = []
            students_per_class = total_students // 3
            
            birth_years = [
                (2012, "SMP7"),  # Grade 7: age 12-13
                (2011, "SMP8"),  # Grade 8: age 13-14
                (2010, "SMP9"),  # Grade 9: age 14-15
            ]
            
            student_id = start_id
            for birth_year, class_name in birth_years:
                for _ in range(students_per_class):
                    month = random.randint(1, 12)
                    day = random.randint(1, 28)
                    dob = f"{birth_year}-{month:02d}-{day:02d}"
                    
                    name = f"{random.choice(self.FIRST_NAMES)} {random.choice(self.LAST_NAMES)}"
                    
                    age_years = self._calc_age_years(dob)
                    akg_group = self._age_to_akg_group(age_years)
                    
                    student = {
                        "name": name,
                        "student_id": f"{self.school_data['npsn']}{student_id:05d}",
                        "class_level": class_name,
                        "dob": dob,
                        "age_years": age_years,
                        "akg_group": akg_group,
                    }
                    
                    students.append(student)
                    student_id += 1
            
            return students
        except Exception as e:
            print(f"Error generating SMP students: {e}")
            return []
    
    def _generate_sma_students(self, total_students: int, start_id: int) -> List[Dict]:
        """Generate SMA (grades 10-12) students"""
        try:
            students = []
            students_per_class = total_students // 2
            
            birth_years = [
                (2008, "SMA10"),  # Grade 10: age 15-16
                (2007, "SMA11"),  # Grade 11: age 16-17
            ]
            
            student_id = start_id
            for birth_year, class_name in birth_years:
                for _ in range(students_per_class):
                    month = random.randint(1, 12)
                    day = random.randint(1, 28)
                    dob = f"{birth_year}-{month:02d}-{day:02d}"
                    
                    name = f"{random.choice(self.FIRST_NAMES)} {random.choice(self.LAST_NAMES)}"
                    
                    age_years = self._calc_age_years(dob)
                    akg_group = self._age_to_akg_group(age_years)
                    
                    student = {
                        "name": name,
                        "student_id": f"{self.school_data['npsn']}{student_id:05d}",
                        "class_level": class_name,
                        "dob": dob,
                        "age_years": age_years,
                        "akg_group": akg_group,
                    }
                    
                    students.append(student)
                    student_id += 1
            
            return students
        except Exception as e:
            print(f"Error generating SMA students: {e}")
            return []
    
    def _generate_paud_students(self, total_students: int, start_id: int) -> List[Dict]:
        """Generate PAUD/TK (ages 2-5) students"""
        try:
            students = []
            
            student_id = start_id
            for _ in range(total_students):
                # Random birth year 2020-2022 (ages 2-4)
                birth_year = random.randint(2020, 2022)
                month = random.randint(1, 12)
                day = random.randint(1, 28)
                dob = f"{birth_year}-{month:02d}-{day:02d}"
                
                name = f"{random.choice(self.FIRST_NAMES)} {random.choice(self.LAST_NAMES)}"
                
                age_years = self._calc_age_years(dob)
                akg_group = "paud_tk"
                
                student = {
                    "name": name,
                    "student_id": f"{self.school_data['npsn']}{student_id:05d}",
                    "class_level": "PAUD",
                    "dob": dob,
                    "age_years": age_years,
                    "akg_group": akg_group,
                }
                
                students.append(student)
                student_id += 1
            
            return students
        except Exception as e:
            print(f"Error generating PAUD students: {e}")
            return []
    
    def _calc_age_years(self, dob_str: str) -> int:
        """Calculate age in years from DOB string"""
        try:
            dob = datetime.strptime(dob_str, "%Y-%m-%d").date()
            today = date.today()
            age = today.year - dob.year - ((today.month, today.day) < (dob.month, dob.day))
            return age
        except Exception as e:
            print(f"Error calculating age: {e}")
            return 0
    
    def _age_to_akg_group(self, age_years: int) -> Optional[str]:
        """Map age to AKG group"""
        try:
            for min_age, max_age, group in self.AGE_TO_GROUP:
                if min_age <= age_years <= max_age:
                    return group
            return None
        except Exception as e:
            print(f"Error mapping age: {e}")
            return None
    
    def get_akg_distribution(self) -> Dict[str, int]:
        """Get distribution of students by AKG group"""
        try:
            distribution = {}
            for _, _, group in self.AGE_TO_GROUP:
                distribution[group] = 0
            
            for student in self.students:
                group = student.get("akg_group")
                if group:
                    distribution[group] = distribution.get(group, 0) + 1
            
            return distribution
        except Exception as e:
            print(f"Error getting distribution: {e}")
            return {}
    
    def get_summary(self) -> Dict:
        """Get registry summary"""
        try:
            distribution = self.get_akg_distribution()
            
            return {
                "school": {
                    "npsn": self.school_data.get("npsn"),
                    "name": self.school_data.get("name"),
                    "address": self.school_data.get("address"),
                    "city": self.school_data.get("city"),
                    "level": self.school_data.get("level")
                },
                "total_students": len(self.students),
                "akg_distribution": distribution,
                "is_synthetic": self.school_data.get("is_mock", False)
            }
        except Exception as e:
            print(f"Error getting summary: {e}")
            return {}


if __name__ == "__main__":
    print("=== SCHOOL REGISTRY WITH DAPODIK API ===\n")
    
    registry = SchoolRegistry()
    
    # Search school
    print("1. Searching DAPODIK for school...\n")
    school = registry.search_school("SDN Sudirman 01 Jakarta")
    
    if school:
        print(f"Found: {school['name']}")
        print(f"NPSN: {school['npsn']}")
        print(f"Address: {school['address']}")
        print(f"City: {school['city']}")
        print(f"Level: {school['level']}")
        print(f"Is Mock Data: {school.get('is_mock', False)}\n")
        
        # Generate synthetic students
        print("2. Generating synthetic student data...\n")
        students = registry.generate_synthetic_students()
        print(f"Generated {len(students)} students\n")
        
        # Show distribution
        print("3. AKG Group Distribution:")
        distribution = registry.get_akg_distribution()
        for group, count in distribution.items():
            if count > 0:
                print(f"  {group}: {count} students")
        
        # Show sample students
        print("\n4. Sample students:")
        for student in students[:5]:
            print(f"  {student['name']} (ID: {student['student_id']}) - Class: {student['class_level']} - AKG: {student['akg_group']}")
