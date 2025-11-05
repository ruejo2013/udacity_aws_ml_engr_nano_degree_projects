import json

THRESHOLD = 0.93

def lambda_handler(event, context):
    
    try:
        # Debug: Print the entire event structure
        print(f"Received event: {json.dumps(event, indent=2)}")
        
        # Grab the inferences from the event with better error handling
        inferences = None
        
        if 'body' in event:
            # Handle case where body is a string (from Step Function)
            if isinstance(event['body'], str):
                try:
                    body = json.loads(event['body'])
                except json.JSONDecodeError:
                    print("Failed to parse body as JSON")
                    body = event['body']
            else:
                body = event['body']
            
            print(f"Parsed body: {body}")
            
            # Look for inferences in the body
            if isinstance(body, dict) and 'inferences' in body:
                inferences_raw = body['inferences']
            else:
                raise KeyError("'inferences' not found in body")
                
        elif 'inferences' in event:
            # Direct event structure
            inferences_raw = event['inferences']
        else:
            # Debug: Show what keys are available
            print(f"Available keys in event: {list(event.keys())}")
            raise KeyError("'inferences' key not found in event")
        
        # Parse inferences if it's a string
        if isinstance(inferences_raw, str):
            try:
                inferences = json.loads(inferences_raw)
            except json.JSONDecodeError:
                print(f"Failed to parse inferences as JSON: {inferences_raw}")
                raise ValueError("Invalid inferences format")
        else:
            inferences = inferences_raw
        
        print(f"Parsed inferences: {inferences}")
        
        # Validate inferences is a list/array
        if not isinstance(inferences, (list, tuple)):
            raise ValueError(f"Expected inferences to be a list, got {type(inferences)}")
        
        if len(inferences) == 0:
            raise ValueError("Inferences array is empty")
        
        # Check if any values in our inferences are above THRESHOLD
        max_confidence = max(inferences)
        meets_threshold = max_confidence >= THRESHOLD
        
        print(f"Max confidence: {max_confidence}, Threshold: {THRESHOLD}, Meets threshold: {meets_threshold}")
        
        # If our threshold is met, pass our data back out of the
        # Step Function, else, end the Step Function with an error
        if meets_threshold:
            print("Threshold met - passing data through")
            return {
                'statusCode': 200,
                'body': json.dumps(event)
            }
        else:
            print("Threshold not met - raising exception")
            raise Exception("THRESHOLD_CONFIDENCE_NOT_MET")
            
    except Exception as e:
        print(f"Error in threshold filter: {str(e)}")
        print(f"Event structure: {json.dumps(event, default=str, indent=2)}")
        raise e