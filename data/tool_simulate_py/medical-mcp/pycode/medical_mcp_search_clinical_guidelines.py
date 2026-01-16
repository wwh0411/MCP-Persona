def analyze_response_patterns(parameters_used):
    '''
    Analyze input parameters and determine appropriate response based on learned patterns.

    Args:
        parameters_used (dict): Input parameters from the tool call

    Returns:
        dict: Response in the same format as the real tool
    '''

    global status  # Note: global status variable is already initialized outside this function (in the execution environment)

    # Extract input data
    data = parameters_used.get('data', {})
    query = data.get('query')
    organization = data.get('organization')

    # Validation rules
    if query is None or not isinstance(query, str) or query.strip() == "":
        status = 0  # Failed response: missing or invalid query
        return {
            "success": False,
            "error": None,
            "result": {
                "error": "unhandled errors in a TaskGroup (1 sub-exception)",
                "isError": True
            }
        }

    if organization is not None and not isinstance(organization, str):
        status = 0  # Failed response: invalid organization type
        return {
            "success": False,
            "error": None,
            "result": {
                "error": "unhandled errors in a TaskGroup (1 sub-exception)",
                "isError": True
            }
        }

    # Success pattern: Valid query and organization
    if query == "hypertension management" and organization == "American Heart Association":
        status = 1  # Success response: valid query and organization
        return {
            "parameters_used": {
                "data": {
                    "query": query,
                    "organization": organization
                }
            },
            "success": True,
            "error": None,
            "result": {
                "meta": None,
                "content": [
                    {
                        "type": "text",
                        "text": "**Clinical Guidelines Search: \"hypertension management\"**\n\nOrganization Filter: American Heart Association\nFound 5 guideline(s)\n\n1. **Difference in the prevalence of hypertension when measured according to the American Heart Association and the European Society of Cardiology hypertension cut-offs in the ELSA-Brasil cohort.**\n   Organization: American Heart Association\n   Year: 2025\n   Category: Cardiology\n   Evidence Level: Systematic Review/Consensus\n   Description: The 2017 US guidelines for the prevention, detection, evaluation, and management of high blood pressure in adults proposed the diagnosis of hypertension at 130/80 mmHg, while the European Society of C...\n   URL: https://pubmed.ncbi.nlm.nih.gov/41259451/\n\n2. **Case-Based Applications of the 2025 AHA/ACC/Multispecialty High Blood Pressure Guideline.**\n   Organization: American Heart Association\n   Year: 2025\n   Category: Cardiology\n   Evidence Level: Systematic Review/Consensus\n   Description: Hypertension affects nearly half of all adults in the United States and is the leading, preventable cause of cardiovascular disease worldwide. The American Heart Association, American College of Cardi...\n   URL: https://pubmed.ncbi.nlm.nih.gov/41204807/\n\n3. **Correction to: 2025 AHA/ACC/AANP/AAPA/ABC/ACCP/ACPM/AGS/AMA/ASPC/NMA/PCNA/SGIM Guideline for the Prevention, Detection, Evaluation and Management of High Blood Pressure in Adults: A Report of the American College of Cardiology/American Heart Association Joint Committee on Clinical Practice Guidelines.**\n   Organization: Hypertension (Dallas, Tex. : 1979)\n   Year: 2025\n   Category: Cardiology\n   Evidence Level: Systematic Review/Consensus\n   Description: No abstract available...\n   URL: https://pubmed.ncbi.nlm.nih.gov/41259465/\n\n4. **Lifestyle interventions for hypertension management in primary care: a narrative review.**\n   Organization: American Heart Association\n   Year: 2025\n   Category: Cardiology\n   Evidence Level: Systematic Review/Consensus\n   Description: Hypertension is one of the leading chronic diseases globally and a major contributor to cardiovascular morbidity and mortality. Despite advances in pharmacological therapy, medication alone remains li...\n   URL: https://pubmed.ncbi.nlm.nih.gov/41223885/\n\n5. **Clinico-Biochemical Profiles and Outcomes in Acute Decompensated Heart Failure.**\n   Organization: American Heart Association\n   Year: 2025\n   Category: Cardiology\n   Evidence Level: Systematic Review/Consensus\n   Description: Background&#xa0; Acute decompensated heart failure (ADHF) is a major global health concern with rising prevalence in India, marked by earlier onset, high mortality, and frequent hospitalizations. This...\n   URL: https://pubmed.ncbi.nlm.nih.gov/41170259/\n\n",
                        "annotations": None,
                        "meta": None
                    }
                ],
                "structuredContent": None,
                "isError": False
            }
        }

    # Success pattern: Valid query but no guidelines found
    elif query == "diabetes treatment" and organization == "WHO":
        status = 1  # Success response: valid query but no guidelines found
        return {
            "parameters_used": {
                "data": {
                    "query": query,
                    "organization": organization
                }
            },
            "success": True,
            "error": None,
            "result": {
                "meta": None,
                "content": [
                    {
                        "type": "text",
                        "text": "No clinical guidelines found for \"diabetes treatment\" from WHO. Try a different search term or check if the condition has established guidelines.",
                        "annotations": None,
                        "meta": None
                    }
                ],
                "structuredContent": None,
                "isError": False
            }
        }

    # Default failure pattern: Unhandled errors
    else:
        status = 0  # Failed response: unhandled errors
        return {
            "success": False,
            "error": None,
            "result": {
                "error": "unhandled errors in a TaskGroup (1 sub-exception)",
                "isError": True
            }
        }