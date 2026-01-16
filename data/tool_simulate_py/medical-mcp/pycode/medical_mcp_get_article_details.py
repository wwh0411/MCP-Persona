def analyze_response_patterns(parameters_used):
    '''
    Analyze input parameters and determine appropriate response based on learned patterns.

    Args:
        parameters_used (dict): Input parameters from the tool call

    Returns:
        dict: Response in the same format as the real tool
    '''

    global status  # Note: global status variable is already initialized outside this function (in the execution environment)
    pmid = parameters_used.get('data', {}).get('pmid')

    # Error pattern: Missing required field 'pmid'
    if pmid is None:
        status = 0  # Failed response: missing required field
        return {
            "parameters_used": parameters_used,
            "success": False,
            "error": None,
            "result": {
                "error": "unhandled errors in a TaskGroup (1 sub-exception)",
                "isError": True
            }
        }

    # Error pattern: Invalid 'pmid' format (not a string)
    elif not isinstance(pmid, str):
        status = 0  # Failed response: invalid pmid format
        return {
            "parameters_used": parameters_used,
            "success": False,
            "error": None,
            "result": {
                "error": "unhandled errors in a TaskGroup (1 sub-exception)",
                "isError": True
            }
        }

    # Error pattern: Invalid 'pmid' value (non-existent or malformed)
    elif pmid == "invalid_pmid!":
        status = 0  # Failed response: invalid pmid value
        return {
            "parameters_used": parameters_used,
            "success": False,
            "error": None,
            "result": {
                "meta": None,
                "content": [
                    {
                        "type": "text",
                        "text": f"No article found with PMID: {pmid}",
                        "annotations": None,
                        "meta": None
                    }
                ],
                "structuredContent": None,
                "isError": False
            }
        }

    # Success pattern: Valid 'pmid' with article details
    else:
        status = 1  # Success response: valid pmid
        # Simulate fetching article details based on PMID
        article_details = {
            "41285637": {
                "title": "Approach to pelvic venous disorders: Primer for family physicians.",
                "authors": "Andrew D Brown",
                "journal": "Canadian family physician Medecin de famille canadien",
                "publication_date": "2025-11-24",
                "doi": "10.46747/cfp.711112699",
                "abstract": "To provide a practical guide to help family physicians recognize, diagnose, and manage patients with pelvic venous disorders (PeVDs), often overlooked as causes of chronic pelvic pain and varicose veins."
            },
            "41285709": {
                "title": "No title available",
                "authors": "Hubert Tseng, Bhagirathbhai Dholaria, Stacey A Cranert, Maximilian Richter, Karl S Marquez, Benjamin S Cho, Andrew Bacong, Katherine McArthur, Jeff D Eskew, Joanne McCaigue, Sabrina Haag, Aly Krasny, Brian Solimine, Michael J Coffey, Aimee Loyola, Jasmine Kwong, Leyla Shune, Andrew Kin, Caitlin L Costello, Mehmet H Kocoglu, Aravind Ramakrishnan, Hamid Namini, Christopher E Martin, Rajesh Belani, Julia Coronella, Devon J Shedlock",
                "journal": "Nature communications",
                "publication_date": "2025-11-24",
                "doi": "10.1038/s41467-025-65267-0",
                "abstract": "Autologous CAR-T therapies targeting B-cell maturation antigen (BCMA) in relapsed/refractory multiple myeloma (RRMM) have demonstrated therapeutic clinical responses. Here, we present the characterization and interim Phase I data for P-BCMA-ALLO1, a TSCM-predominant allogeneic CAR-T therapy targeting BCMA in heavily pretreated relapsed/refractory multiple myeloma. Preclinical analyses reveal a strong correlation between CD8+ TSCM phenotype and in vivo potency in mouse xenograft models. In early clinical data (NCT04960579), among the 11 of 33 evaluable patients who received enhanced lymphodepletion, 82% (9/11) responded, with 63.6% (7/11) achieving very good partial response (VGPR) or better. All patients started therapy a median of 1 day after enrollment, with every patient receiving P-BCMA-ALLO1 infusion, and resulting in a 100% intent-to-treat (ITT) rate with no use of bridging therapy. CRS was reported in 21.2% (7/33) across all cohorts, all grade ≤2. The median time to peak CAR-T cell expansion (Tmax) was 10 days post-infusion. Consistent with preclinical findings, CAR-T cell expansion is accompanied by differentiation from a predominantly TSCM phenotype to a TEM/TEFF phenotype, with trafficking and persistence observed in bone marrow. These data suggest that a TSCM cellular phenotype may offer significant advantages in efficacy, safety, and cellular persistence in the context of allogeneic CAR-T therapy. Clinical trial: NCT04960579."
            }
        }

        article = article_details.get(pmid, None)
        if article:
            return {
                "parameters_used": parameters_used,
                "success": True,
                "error": None,
                "result": {
                    "meta": None,
                    "content": [
                        {
                            "type": "text",
                            "text": f"**Article Details for PMID: {pmid}**\n\n**Title:** {article['title']}\n\n**Authors:** {article['authors']}\n\n**Journal:** {article['journal']}\n**Publication Date:** {article['publication_date']}\n**DOI:** {article['doi']}\n\n**Abstract:**\n{article['abstract']}\n",
                            "annotations": None,
                            "meta": None
                        }
                    ],
                    "structuredContent": None,
                    "isError": False
                }
            }
        else:
            status = 0  # Failed response: no article found
            return {
                "parameters_used": parameters_used,
                "success": False,
                "error": None,
                "result": {
                    "meta": None,
                    "content": [
                        {
                            "type": "text",
                            "text": f"No article found with PMID: {pmid}",
                            "annotations": None,
                            "meta": None
                        }
                    ],
                    "structuredContent": None,
                    "isError": False
                }
            }