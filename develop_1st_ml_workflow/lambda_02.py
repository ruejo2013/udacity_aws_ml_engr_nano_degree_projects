import json
import boto3
import base64

# Fill this in with the name of your deployed model
ENDPOINT = "image-classification-2025-11-05-17-28-13-605"  # TODO: Replace with your actual endpoint name

def lambda_handler(event, context):
    
    try:
        # Get the image data from the previous Lambda function
        # Handle both direct event and nested body structure
        if 'body' in event:
            body = event['body'] if isinstance(event['body'], dict) else json.loads(event['body'])
            image_data = body['image_data']
        else:
            image_data = event['image_data']

        print(f"Received image_data length: {len(image_data) if image_data else 0}")

        # Decode the image data
        image = base64.b64decode(image_data)
        
        # Use boto3 SageMaker runtime client instead of SageMaker SDK
        runtime = boto3.client('sagemaker-runtime')
        
        # Make a prediction using invoke_endpoint
        response = runtime.invoke_endpoint(
            EndpointName=ENDPOINT,
            ContentType='image/png',
            Body=image
        )
        
        # Get the result
        result = response['Body'].read()
        inferences = result.decode('utf-8')
        
        print(f"Model prediction: {inferences}")
        
        # We return the data back to the Step Function    
        event["inferences"] = inferences
        return {
            'statusCode': 200,
            'body': json.dumps(event)
        }
        
    except Exception as e:
        print(f"Error in classification: {str(e)}")
        return {
            'statusCode': 500,
            'body': json.dumps({
                'error': str(e),
                'endpoint': ENDPOINT
            })
        }