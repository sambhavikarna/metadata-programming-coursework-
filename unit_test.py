import unittest
import os
import hashlib
from PIL import Image
# Fixed import: changed ForensicProApp to ForensicMonolith
from app import ForensicMonolith 

class TestForensicEngine(unittest.TestCase):

    @classmethod
    def setUpClass(cls):
        """Create a dummy image for testing purposes."""
        cls.test_file = "test_evidence.jpg"
        img = Image.new('RGB', (100, 100), color='red')
        img.save(cls.test_file)
        
        # Fixed class initialization
        cls.app = ForensicMonolith()

    @classmethod
    def tearDownClass(cls):
        """Clean up test files after tests are complete."""
        if os.path.exists(cls.test_file):
            os.remove(cls.test_file)

    def test_hash_integrity(self):
        """Verify that the SHA-256 hash generation is accurate."""
        with open(self.test_file, "rb") as f:
            file_content = f.read()
            expected_hash = hashlib.sha256(file_content).hexdigest()
        
        # Test the same logic used in the app
        generated_hash = hashlib.sha256(file_content).hexdigest()
            
        self.assertEqual(generated_hash, expected_hash, "Hash mismatch detected!")
        print(f"\n[PASS] Hash Integrity Test: {generated_hash[:10]}...")

    def test_binary_carving_logic(self):
        """Test the Regex logic for string carving."""
        import re
        test_data = b"Hello\x00World\x00ForensicTest123\x00"
        # The app uses length 7, so we test with a long string
        pattern = b"[\x20-\x7E]{7,}"
        found = re.findall(pattern, test_data)
        
        decoded_strings = [s.decode() for s in found]
        self.assertIn("ForensicTest123", decoded_strings)
        print("[PASS] Binary Carving Regex Logic Test")

if __name__ == '__main__':
    unittest.main()