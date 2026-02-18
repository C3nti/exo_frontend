"""Check the actual cluster state structure."""

import requests
import json

base_url = "http://192.168.1.139:52415"

print("Fetching cluster state...")
print("=" * 50)

try:
    response = requests.get(f"{base_url}/state")
    
    if response.status_code == 200:
        state = response.json()
        
        print("Full cluster state:")
        print(json.dumps(state, indent=2))
        
        print("\n" + "=" * 50)
        print("Instances structure:")
        print("=" * 50)
        
        instances = state.get('instances', {})
        print(f"Type of instances: {type(instances)}")
        print(f"Number of instances: {len(instances) if isinstance(instances, dict) else 'N/A'}")
        
        if isinstance(instances, dict):
            for instance_id, instance_data in instances.items():
                print(f"\nInstance ID: {instance_id}")
                print(f"Instance data type: {type(instance_data)}")
                print(f"Instance data: {instance_data}")
                
                if isinstance(instance_data, dict):
                    model_id = instance_data.get('model_id', instance_id)
                    print(f"Extracted model_id: {model_id}")
        else:
            print(f"Instances is not a dict: {instances}")
            
    else:
        print(f"Error {response.status_code}: {response.text}")
        
except Exception as e:
    print(f"Exception: {type(e).__name__}: {e}")
