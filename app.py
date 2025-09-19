import streamlit as st
import pandas as pd
import json
from collections import defaultdict
from wordcloud import WordCloud
import matplotlib.pyplot as plt
from textblob import TextBlob
import plotly.graph_objects as go

# Set up the Streamlit page
st.set_page_config(
    page_title="Corporate Digital Disclosure and Accountability Bill Analysis",
    page_icon="⚖️",
    layout="wide",
)

# ----------------------------------------------------------
# Data Loading and Preprocessing
# ----------------------------------------------------------

# Raw data from the user's prompt
bill_json = [
    {
        "bill_id": "PS25035-B001",
        "title": "Corporate Digital Disclosure and Accountability Bill",
        "ministry": "Ministry of Corporate Affairs",
        "published_date": "2023-07-12",
        "summary": "Establishes mandatory standardized digital disclosure requirements for companies and strengthens accountability mechanisms for corporate filings.",
        "clauses": [
            {
                "clause_id": "PS25035-B001-C1",
                "clause_number": "1",
                "clause_text": "All companies incorporated in India shall submit annual financial statements and material disclosures through the national corporate digital registry in a standardized machine-readable format.",
                "keywords": ["disclosure", "digital registry", "reporting"]
            },
            {
                "clause_id": "PS25035-B001-C2",
                "clause_number": "2",
                "clause_text": "Companies shall maintain records of data provenance and implement access controls to ensure integrity and auditability of submitted information.",
                "keywords": ["data integrity", "access control", "audit"]
            },
            {
                "clause_id": "PS25035-B001-C3",
                "clause_number": "3",
                "clause_text": "Non-compliance with filing standards shall attract administrative penalties proportionate to company turnover and repeated offences may result in officer-level disqualification.",
                "keywords": ["penalty", "compliance", "officer disqualification"]
            },
            {
                "clause_id": "PS25035-B001-C4",
                "clause_number": "4",
                "clause_text": "Companies below a prescribed threshold by turnover or employee count shall be eligible for phased compliance timelines as provided by the registrar.",
                "keywords": ["exemption", "threshold", "phased compliance"]
            },
            {
                "clause_id": "PS25035-B001-C5",
                "clause_number": "5",
                "clause_text": "The registrar shall publish quarterly compliance reports and maintain a public index of firms with unresolved reporting obligations.",
                "keywords": ["reporting", "public index", "transparency"]
            }
        ],
        "tags": ["corporate governance", "digitalization"],
        "expected_impact": "Improves transparency of corporate filings and reduces manual reconciliation costs for regulators and stakeholders.",
        "jurisdiction": "India"
    }
]

comments_json = [
    {"comment_id": "PS25035-B001-COM042", "bill_id": "PS25035-B001", "clause_referred": "PS25035-B001-C3", "timestamp": "2023-07-15T02:49:15", "stakeholder_type": "government_body", "full_text": "This provision is welcome — should reduce manual work for regulators", "stance": "support"},
    {"comment_id": "PS25035-B001-COM064", "bill_id": "PS25035-B001", "clause_referred": "PS25035-B001-C3", "timestamp": "2023-07-18T17:23:36", "stakeholder_type": "industry", "full_text": "Suggest amending clause to exempt entities under INR X turnover — replace threshold text accordingly Proposed edit: change the penalty calculation to be capped at Y% of turnover", "stance": "amendment_proposed"},
    {"comment_id": "PS25035-B001-COM041", "bill_id": "PS25035-B001", "clause_referred": "PS25035-B001-C5", "timestamp": "2023-07-15T05:47:41", "stakeholder_type": "government_body", "full_text": "Please clarify ki kaunsa timeline applicable hoga, opposed: the penalty structure is too harsh and may hurt startups Opposed: the penalty structure is too harsh and may hurt startups", "stance": "oppose"},
    {"comment_id": "PS25035-B001-COM094", "bill_id": "PS25035-B001", "clause_referred": None, "timestamp": "2023-07-13T19:38:21", "stakeholder_type": "ngo", "full_text": "Opposed: the penalty structure is too harsh and may hurt startups", "stance": "oppose"},
    {"comment_id": "PS25035-B001-COM039", "bill_id": "PS25035-B001", "clause_referred": "PS25035-B001-C2", "timestamp": "2023-07-17T00:12:06", "stakeholder_type": "industry", "full_text": "Concerned about how the national registry will handle PII and data provenance at scale (documentation process lengthy hai). Concerned about how the national registry will handle PII and data provenance at scale", "stance": "implementation_concern"},
    {"comment_id": "PS25035-B001-COM100", "bill_id": "PS25035-B001", "clause_referred": "PS25035-B001-C2", "timestamp": "2023-07-15T23:50:41", "stakeholder_type": "industry", "full_text": "Practical challenge: registrar capacity and quarterly reporting cadence may be infeasible Implementation concern: small companies lack resources to produce machine-readable outputs (thoda relax kar do).", "stance": "implementation_concern"},
    {"comment_id": "PS25035-B001-COM018", "bill_id": "PS25035-B001", "clause_referred": None, "timestamp": "2023-07-14T07:55:34", "stakeholder_type": "industry", "full_text": "Need clarification: are officer disqualifications triggered only after repeated offences? (thoda relax kar do).", "stance": "clarification_requested"},
    {"comment_id": "PS25035-B001-COM011", "bill_id": "PS25035-B001", "clause_referred": "PS25035-B001-C3", "timestamp": "2023-07-12T21:25:10", "stakeholder_type": "academic", "full_text": "Propose to replace '30 days' with '60 days' for compliance timelines to allow phasing (isse compliance aasaan hogi).", "stance": "amendment_proposed"},
    {"comment_id": "PS25035-B001-COM080", "bill_id": "PS25035-B001", "clause_referred": "PS25035-B001-C4", "timestamp": "2023-07-14T18:29:10", "stakeholder_type": "ngo", "full_text": "Implementation concern: small companies lack resources to produce machine-readable outputs Practical challenge: registrar capacity and quarterly reporting cadence may be infeasible", "stance": "implementation_concern"},
    {"comment_id": "PS25035-B001-COM006", "bill_id": "PS25035-B001", "clause_referred": "PS25035-B001-C2", "timestamp": "2023-07-16T03:52:27", "stakeholder_type": "government_body", "full_text": "This will increase compliance burden without clear benefit to taxpayers", "stance": "oppose"},
    {"comment_id": "PS25035-B001-COM096", "bill_id": "PS25035-B001", "clause_referred": "PS25035-B001-C5", "timestamp": "2023-07-14T03:17:16", "stakeholder_type": "law_firm", "full_text": "Thoda relax kar do, this will increase compliance burden without clear benefit to taxpayers", "stance": "oppose"},
    {"comment_id": "PS25035-B001-COM069", "bill_id": "PS25035-B001", "clause_referred": "PS25035-B001-C5", "timestamp": "2023-07-13T23:34:46", "stakeholder_type": "citizen", "full_text": "Bhai, implementation tricky lagta hai, please clarify whether related-party disclosures are in scope of 'material disclosures' Need clarification: are officer disqualifications triggered only after repeated offences? Need clarification: are officer disqualifications triggered only after repeated offences?", "stance": "clarification_requested"},
    {"comment_id": "PS25035-B001-COM060", "bill_id": "PS25035-B001", "clause_referred": "PS25035-B001-C4", "timestamp": "2023-07-14T11:09:49", "stakeholder_type": "ngo", "full_text": "Yeh bahut useful hai, proposed edit: change the penalty calculation to be capped at y% of turnover", "stance": "amendment_proposed"},
    {"comment_id": "PS25035-B001-COM092", "bill_id": "PS25035-B001", "clause_referred": "PS25035-B001-C1", "timestamp": "2023-07-16T18:05:07", "stakeholder_type": "ngo", "full_text": "We support this clause as it improves transparency and eases regulatory reconciliation Please clarify ki kaunsa timeline applicable hoga, this provision is welcome — should reduce manual work for regulators", "stance": "support"},
    {"comment_id": "PS25035-B001-COM040", "bill_id": "PS25035-B001", "clause_referred": "PS25035-B001-C4", "timestamp": "2023-07-17T19:20:16", "stakeholder_type": "academic", "full_text": "This provision is welcome — should reduce manual work for regulators", "stance": "support"},
    {"comment_id": "PS25035-B001-COM044", "bill_id": "PS25035-B001", "clause_referred": "PS25035-B001-C2", "timestamp": "2023-07-18T15:17:49", "stakeholder_type": "law_firm", "full_text": "This will increase compliance burden without clear benefit to taxpayers We oppose this clause because it imposes disproportionate costs on small firms This will increase compliance burden without clear benefit to taxpayers", "stance": "oppose"},
    {"comment_id": "PS25035-B001-COM014", "bill_id": "PS25035-B001", "clause_referred": "PS25035-B001-C1", "timestamp": "2023-07-17T23:47:29", "stakeholder_type": "government_body", "full_text": "Suggest amending clause to exempt entities under INR X turnover — replace threshold text accordingly", "stance": "amendment_proposed"},
    {"comment_id": "PS25035-B001-COM097", "bill_id": "PS25035-B001", "clause_referred": "PS25035-B001-C3", "timestamp": "2023-07-12T08:30:47", "stakeholder_type": "law_firm", "full_text": "Need clarification: are officer disqualifications triggered only after repeated offences?", "stance": "clarification_requested"},
    {"comment_id": "PS25035-B001-COM050", "bill_id": "PS25035-B001", "clause_referred": "PS25035-B001-C1", "timestamp": "2023-07-18T23:43:46", "stakeholder_type": "industry", "full_text": "Isse compliance aasaan hogi, we oppose this clause because it imposes disproportionate costs on small firms Yeh bahut useful hai, we oppose this clause because it imposes disproportionate costs on small firms", "stance": "oppose"},
    {"comment_id": "PS25035-B001-COM062", "bill_id": "PS25035-B001", "clause_referred": "PS25035-B001-C2", "timestamp": "2023-07-14T00:30:54", "stakeholder_type": "government_body", "full_text": "Isse compliance aasaan hogi, this provision is welcome — should reduce manual work for regulators", "stance": "support"},
    {"comment_id": "PS25035-B001-COM053", "bill_id": "PS25035-B001", "clause_referred": "PS25035-B001-C4", "timestamp": "2023-07-17T13:29:31", "stakeholder_type": "industry", "full_text": "Ye clause vague hai, this provision is welcome — should reduce manual work for regulators", "stance": "support"},
    {"comment_id": "PS25035-B001-COM095", "bill_id": "PS25035-B001", "clause_referred": "PS25035-B001-C4", "timestamp": "2023-07-18T10:44:44", "stakeholder_type": "government_body", "full_text": "We oppose this clause because it imposes disproportionate costs on small firms Please clarify ki kaunsa timeline applicable hoga, we oppose this clause because it imposes disproportionate costs on small firms", "stance": "oppose"},
    {"comment_id": "PS25035-B001-COM081", "bill_id": "PS25035-B001", "clause_referred": "PS25035-B001-C4", "timestamp": "2023-07-16T17:38:03", "stakeholder_type": "ngo", "full_text": "Proposed edit: change the penalty calculation to be capped at Y% of turnover", "stance": "amendment_proposed"},
    {"comment_id": "PS25035-B001-COM010", "bill_id": "PS25035-B001", "clause_referred": "PS25035-B001-C4", "timestamp": "2023-07-17T23:39:40", "stakeholder_type": "ngo", "full_text": "Practical challenge: registrar capacity and quarterly reporting cadence may be infeasible", "stance": "implementation_concern"},
    {"comment_id": "PS25035-B001-COM045", "bill_id": "PS25035-B001", "clause_referred": "PS25035-B001-C3", "timestamp": "2023-07-18T14:11:56", "stakeholder_type": "law_firm", "full_text": "Supportive of the standardized digital filing requirement; it will streamline reporting", "stance": "support"},
    {"comment_id": "PS25035-B001-COM022", "bill_id": "PS25035-B001", "clause_referred": "PS25035-B001-C1", "timestamp": "2023-07-12T16:41:08", "stakeholder_type": "academic", "full_text": "Please clarify ki kaunsa timeline applicable hoga, we support this clause as it improves transparency and eases regulatory reconciliation We support this clause as it improves transparency and eases regulatory reconciliation We support this clause as it improves transparency and eases regulatory reconciliation", "stance": "support"},
    {"comment_id": "PS25035-B001-COM026", "bill_id": "PS25035-B001", "clause_referred": "PS25035-B001-C1", "timestamp": "2023-07-12T05:25:36", "stakeholder_type": "academic", "full_text": "Opposed: the penalty structure is too harsh and may hurt startups", "stance": "oppose"},
    {"comment_id": "PS25035-B001-COM065", "bill_id": "PS25035-B001", "clause_referred": None, "timestamp": "2023-07-18T20:29:32", "stakeholder_type": "ngo", "full_text": "Ye clause vague hai, concerned about how the national registry will handle pii and data provenance at scale", "stance": "implementation_concern"},
    {"comment_id": "PS25035-B001-COM098", "bill_id": "PS25035-B001", "clause_referred": "PS25035-B001-C4", "timestamp": "2023-07-17T11:00:08", "stakeholder_type": "government_body", "full_text": "We support this clause as it improves transparency and eases regulatory reconciliation (isse compliance aasaan hogi).", "stance": "support"},
    {"comment_id": "PS25035-B001-COM020", "bill_id": "PS25035-B001", "clause_referred": "PS25035-B001-C5", "timestamp": "2023-07-13T21:04:40", "stakeholder_type": "academic", "full_text": "We oppose this clause because it imposes disproportionate costs on small firms", "stance": "oppose"},
    {"comment_id": "PS25035-B001-COM049", "bill_id": "PS25035-B001", "clause_referred": "PS25035-B001-C3", "timestamp": "2023-07-18T13:48:12", "stakeholder_type": "ngo", "full_text": "This provision is welcome — should reduce manual work for regulators (yeh bahut useful hai). Supportive of the standardized digital filing requirement; it will streamline reporting", "stance": "support"},
    {"comment_id": "PS25035-B001-COM015", "bill_id": "PS25035-B001", "clause_referred": "PS25035-B001-C2", "timestamp": "2023-07-16T16:20:00", "stakeholder_type": "citizen", "full_text": "Suggest amending clause to exempt entities under INR X turnover — replace threshold text accordingly", "stance": "amendment_proposed"},
    {"comment_id": "PS25035-B001-COM037", "bill_id": "PS25035-B001", "clause_referred": None, "timestamp": "2023-07-18T08:33:04", "stakeholder_type": "government_body", "full_text": "Please clarify whether related-party disclosures are in scope of 'material disclosures' (isse compliance aasaan hogi).", "stance": "clarification_requested"},
    {"comment_id": "PS25035-B001-COM079", "bill_id": "PS25035-B001", "clause_referred": "PS25035-B001-C4", "timestamp": "2023-07-15T08:52:26", "stakeholder_type": "law_firm", "full_text": "Bhai, implementation tricky lagta hai, implementation concern: small companies lack resources to produce machine-readable outputs", "stance": "implementation_concern"},
    {"comment_id": "PS25035-B001-COM033", "bill_id": "PS25035-B001", "clause_referred": "PS25035-B001-C3", "timestamp": "2023-07-16T11:25:45", "stakeholder_type": "government_body", "full_text": "Proposed edit: change the penalty calculation to be capped at Y% of turnover Proposed edit: change the penalty calculation to be capped at Y% of turnover", "stance": "amendment_proposed"},
    {"comment_id": "PS25035-B001-COM024", "bill_id": "PS25035-B001", "clause_referred": "PS25035-B001-C1", "timestamp": "2023-07-13T09:37:44", "stakeholder_type": "industry", "full_text": "Need clarification: are officer disqualifications triggered only after repeated offences? Please clarify ki kaunsa timeline applicable hoga, request clarification on the enforcement mechanism and timeline for phased compliance", "stance": "clarification_requested"},
    {"comment_id": "PS25035-B001-COM029", "bill_id": "PS25035-B001", "clause_referred": "PS25035-B001-C1", "timestamp": "2023-07-15T01:24:35", "stakeholder_type": "law_firm", "full_text": "Implementation concern: small companies lack resources to produce machine-readable outputs", "stance": "implementation_concern"},
    {"comment_id": "PS25035-B001-COM099", "bill_id": "PS25035-B001", "clause_referred": None, "timestamp": "2023-07-13T19:34:17", "stakeholder_type": "citizen", "full_text": "This provision is welcome — should reduce manual work for regulators", "stance": "support"},
    {"comment_id": "PS25035-B001-COM005", "bill_id": "PS25035-B001", "clause_referred": "PS25035-B001-C3", "timestamp": "2023-07-12T10:41:09", "stakeholder_type": "law_firm", "full_text": "Propose to replace '30 days' with '60 days' for compliance timelines to allow phasing", "stance": "amendment_proposed"},
    {"comment_id": "PS25035-B001-COM058", "bill_id": "PS25035-B001", "clause_referred": "PS25035-B001-C4", "timestamp": "2023-07-15T20:12:48", "stakeholder_type": "citizen", "full_text": "Proposed edit: change the penalty calculation to be capped at Y% of turnover Suggest amending clause to exempt entities under INR X turnover — replace threshold text accordingly", "stance": "amendment_proposed"},
    {"comment_id": "PS25035-B001-COM034", "bill_id": "PS25035-B001", "clause_referred": "PS25035-B001-C3", "timestamp": "2023-07-16T04:38:03", "stakeholder_type": "citizen", "full_text": "Suggest amending clause to exempt entities under INR X turnover — replace threshold text accordingly", "stance": "amendment_proposed"},
    {"comment_id": "PS25035-B001-COM072", "bill_id": "PS25035-B001", "clause_referred": "PS25035-B001-C3", "timestamp": "2023-07-16T01:27:53", "stakeholder_type": "citizen", "full_text": "Need clarification: are officer disqualifications triggered only after repeated offences?", "stance": "clarification_requested"},
    {"comment_id": "PS25035-B001-COM054", "bill_id": "PS25035-B001", "clause_referred": "PS25035-B001-C3", "timestamp": "2023-07-17T16:44:18", "stakeholder_type": "government_body", "full_text": "We oppose this clause because it imposes disproportionate costs on small firms", "stance": "oppose"},
    {"comment_id": "PS25035-B001-COM004", "bill_id": "PS25035-B001", "clause_referred": "PS25035-B001-C4", "timestamp": "2023-07-16T09:09:13", "stakeholder_type": "academic", "full_text": "We support this clause as it improves transparency and eases regulatory reconciliation We support this clause as it improves transparency and eases regulatory reconciliation", "stance": "support"},
    {"comment_id": "PS25035-B001-COM061", "bill_id": "PS25035-B001", "clause_referred": "PS25035-B001-C4", "timestamp": "2023-07-14T21:27:58", "stakeholder_type": "academic", "full_text": "We support this clause as it improves transparency and eases regulatory reconciliation", "stance": "support"},
    {"comment_id": "PS25035-B001-COM086", "bill_id": "PS25035-B001", "clause_referred": "PS25035-B001-C4", "timestamp": "2023-07-18T19:41:52", "stakeholder_type": "industry", "full_text": "We support this clause as it improves transparency and eases regulatory reconciliation This provision is welcome — should reduce manual work for regulators", "stance": "support"},
    {"comment_id": "PS25035-B001-COM055", "bill_id": "PS25035-B001", "clause_referred": "PS25035-B001-C5", "timestamp": "2023-07-18T17:36:12", "stakeholder_type": "law_firm", "full_text": "Supportive of the standardized digital filing requirement; it will streamline reporting", "stance": "support"},
    {"comment_id": "PS25035-B001-COM021", "bill_id": "PS25035-B001", "clause_referred": "PS25035-B001-C2", "timestamp": "2023-07-17T11:26:20", "stakeholder_type": "citizen", "full_text": "We oppose this clause because it imposes disproportionate costs on small firms", "stance": "oppose"},
    {"comment_id": "PS25035-B001-COM038", "bill_id": "PS25035-B001", "clause_referred": "PS25035-B001-C1", "timestamp": "2023-07-15T15:05:21", "stakeholder_type": "government_body", "full_text": "This will increase compliance burden without clear benefit to taxpayers", "stance": "oppose"},
    {"comment_id": "PS25035-B001-COM087", "bill_id": "PS25035-B001", "clause_referred": "PS25035-B001-C1", "timestamp": "2023-07-18T23:04:26", "stakeholder_type": "government_body", "full_text": "Office-bearers ke liye zyada burden, opposed: the penalty structure is too harsh and may hurt startups We oppose this clause because it imposes disproportionate costs on small firms", "stance": "oppose"},
    {"comment_id": "PS25035-B001-COM090", "bill_id": "PS25035-B001", "clause_referred": "PS25035-B001-C1", "timestamp": "2023-07-18T16:56:21", "stakeholder_type": "ngo", "full_text": "Thoda relax kar do, propose to replace '30 days' with '60 days' for compliance timelines to allow phasing Suggest amending clause to exempt entities under INR X turnover — replace threshold text accordingly", "stance": "amendment_proposed"},
    {"comment_id": "PS25035-B001-COM023", "bill_id": "PS25035-B001", "clause_referred": "PS25035-B001-C4", "timestamp": "2023-07-18T19:46:40", "stakeholder_type": "government_body", "full_text": "This will increase compliance burden without clear benefit to taxpayers", "stance": "oppose"},
    {"comment_id": "PS25035-B001-COM066", "bill_id": "PS25035-B001", "clause_referred": "PS25035-B001-C4", "timestamp": "2023-07-15T16:07:08", "stakeholder_type": "ngo", "full_text": "This provision is welcome — should reduce manual work for regulators Yeh bahut useful hai, supportive of the standardized digital filing requirement; it will streamline reporting", "stance": "support"},
    {"comment_id": "PS25035-B001-COM063", "bill_id": "PS25035-B001", "clause_referred": "PS25035-B001-C4", "timestamp": "2023-07-12T00:26:47", "stakeholder_type": "academic", "full_text": "This provision is welcome — should reduce manual work for regulators", "stance": "support"},
    {"comment_id": "PS25035-B001-COM002", "bill_id": "PS25035-B001", "clause_referred": None, "timestamp": "2023-07-17T20:26:19", "stakeholder_type": "academic", "full_text": "This will increase compliance burden without clear benefit to taxpayers", "stance": "oppose"},
    {"comment_id": "PS25035-B001-COM056", "bill_id": "PS25035-B001", "clause_referred": "PS25035-B001-C1", "timestamp": "2023-07-14T16:24:47", "stakeholder_type": "citizen", "full_text": "This will increase compliance burden without clear benefit to taxpayers Opposed: the penalty structure is too harsh and may hurt startups", "stance": "oppose"},
    {"comment_id": "PS25035-B001-COM068", "bill_id": "PS25035-B001", "clause_referred": "PS25035-B001-C2", "timestamp": "2023-07-14T10:17:36", "stakeholder_type": "government_body", "full_text": "We oppose this clause because it imposes disproportionate costs on small firms Opposed: the penalty structure is too harsh and may hurt startups", "stance": "oppose"},
    {"comment_id": "PS25035-B001-COM091", "bill_id": "PS25035-B001", "clause_referred": "PS25035-B001-C4", "timestamp": "2023-07-18T10:59:59", "stakeholder_type": "citizen", "full_text": "Ye clause vague hai, implementation concern: small companies lack resources to produce machine-readable outputs Practical challenge: registrar capacity and quarterly reporting cadence may be infeasible (office-bearers ke liye zyada burden). Practical challenge: registrar capacity and quarterly reporting cadence may be infeasible", "stance": "implementation_concern"},
    {"comment_id": "PS25035-B001-COM085", "bill_id": "PS25035-B001", "clause_referred": "PS25035-B001-C3", "timestamp": "2023-07-14T22:41:31", "stakeholder_type": "government_body", "full_text": "Please clarify whether related-party disclosures are in scope of 'material disclosures'", "stance": "clarification_requested"},
    {"comment_id": "PS25035-B001-COM052", "bill_id": "PS25035-B001", "clause_referred": "PS25035-B001-C3", "timestamp": "2023-07-16T13:39:52", "stakeholder_type": "law_firm", "full_text": "We oppose this clause because it imposes disproportionate costs on small firms (please clarify ki kaunsa timeline applicable hoga). Opposed: the penalty structure is too harsh and may hurt startups This will increase compliance burden without clear benefit to taxpayers", "stance": "oppose"},
    {"comment_id": "PS25035-B001-COM076", "bill_id": "PS25035-B001", "clause_referred": "PS25035-B001-C3", "timestamp": "2023-07-16T18:08:58", "stakeholder_type": "government_body", "full_text": "Bhai, implementation tricky lagta hai, concerned about how the national registry will handle pii and data provenance at scale", "stance": "implementation_concern"},
    {"comment_id": "PS25035-B001-COM035", "bill_id": "PS25035-B001", "clause_referred": "PS25035-B001-C3", "timestamp": "2023-07-15T19:56:59", "stakeholder_type": "industry", "full_text": "Propose to replace '30 days' with '60 days' for compliance timelines to allow phasing", "stance": "amendment_proposed"},
    {"comment_id": "PS25035-B001-COM075", "bill_id": "PS25035-B001", "clause_referred": None, "timestamp": "2023-07-18T14:42:56", "stakeholder_type": "academic", "full_text": "We oppose this clause because it imposes disproportionate costs on small firms This will increase compliance burden without clear benefit to taxpayers", "stance": "oppose"},
    {"comment_id": "PS25035-B001-COM067", "bill_id": "PS25035-B001", "clause_referred": "PS25035-B001-C3", "timestamp": "2023-07-17T02:57:21", "stakeholder_type": "citizen", "full_text": "Practical challenge: registrar capacity and quarterly reporting cadence may be infeasible (isse compliance aasaan hogi).", "stance": "implementation_concern"},
    {"comment_id": "PS25035-B001-COM089", "bill_id": "PS25035-B001", "clause_referred": None, "timestamp": "2023-07-12T22:11:27", "stakeholder_type": "law_firm", "full_text": "We support this clause as it improves transparency and eases regulatory reconciliation Documentation process lengthy hai, supportive of the standardized digital filing requirement; it will streamline reporting", "stance": "support"},
    {"comment_id": "PS25035-B001-COM001", "bill_id": "PS25035-B001", "clause_referred": "PS25035-B001-C5", "timestamp": "2023-07-17T11:27:25", "stakeholder_type": "citizen", "full_text": "Opposed: the penalty structure is too harsh and may hurt startups This will increase compliance burden without clear benefit to taxpayers", "stance": "oppose"},
    {"comment_id": "PS25035-B001-COM019", "bill_id": "PS25035-B001", "clause_referred": "PS25035-B001-C5", "timestamp": "2023-07-13T02:04:15", "stakeholder_type": "academic", "full_text": "Yeh bahut useful hai, concerned about how the national registry will handle pii and data provenance at scale", "stance": "implementation_concern"},
    {"comment_id": "PS25035-B001-COM078", "bill_id": "PS25035-B001", "clause_referred": None, "timestamp": "2023-07-18T04:07:51", "stakeholder_type": "law_firm", "full_text": "Proposed edit: change the penalty calculation to be capped at Y% of turnover Suggest amending clause to exempt entities under INR X turnover — replace threshold text accordingly Suggest amending clause to exempt entities under INR X turnover — replace threshold text accordingly", "stance": "amendment_proposed"},
    {"comment_id": "PS25035-B001-COM030", "bill_id": "PS25035-B001", "clause_referred": "PS25035-B001-C2", "timestamp": "2023-07-15T11:57:05", "stakeholder_type": "ngo", "full_text": "Opposed: the penalty structure is too harsh and may hurt startups This will increase compliance burden without clear benefit to taxpayers", "stance": "oppose"},
    {"comment_id": "PS25035-B001-COM084", "bill_id": "PS25035-B001", "clause_referred": None, "timestamp": "2023-07-15T00:33:31", "stakeholder_type": "government_body", "full_text": "Practical challenge: registrar capacity and quarterly reporting cadence may be infeasible", "stance": "implementation_concern"},
    {"comment_id": "PS25035-B001-COM074", "bill_id": "PS25035-B001", "clause_referred": "PS25035-B001-C4", "timestamp": "2023-07-14T14:34:48", "stakeholder_type": "academic", "full_text": "Please clarify whether related-party disclosures are in scope of 'material disclosures'", "stance": "clarification_requested"},
    {"comment_id": "PS25035-B001-COM071", "bill_id": "PS25035-B001", "clause_referred": "PS25035-B001-C5", "timestamp": "2023-07-12T15:43:46", "stakeholder_type": "government_body", "full_text": "Please clarify ki kaunsa timeline applicable hoga, this provision is welcome — should reduce manual work for regulators", "stance": "support"},
    {"comment_id": "PS25035-B001-COM009", "bill_id": "PS25035-B001", "clause_referred": "PS25035-B001-C5", "timestamp": "2023-07-13T09:39:01", "stakeholder_type": "academic", "full_text": "This provision is welcome — should reduce manual work for regulators Supportive of the standardized digital filing requirement; it will streamline reporting", "stance": "support"},
    {"comment_id": "PS25035-B001-COM027", "bill_id": "PS25035-B001", "clause_referred": "PS25035-B001-C1", "timestamp": "2023-07-14T13:16:35", "stakeholder_type": "industry", "full_text": "Concerned about how the national registry will handle PII and data provenance at scale Ye clause vague hai, practical challenge: registrar capacity and quarterly reporting cadence may be infeasible", "stance": "implementation_concern"},
    {"comment_id": "PS25035-B001-COM073", "bill_id": "PS25035-B001", "clause_referred": "PS25035-B001-C5", "timestamp": "2023-07-15T23:06:42", "stakeholder_type": "law_firm", "full_text": "Suggest amending clause to exempt entities under INR X turnover — replace threshold text accordingly Suggest amending clause to exempt entities under INR X turnover — replace threshold text accordingly Propose to replace '30 days' with '60 days' for compliance timelines to allow phasing", "stance": "amendment_proposed"},
    {"comment_id": "PS25035-B001-COM017", "bill_id": "PS25035-B001", "clause_referred": "PS25035-B001-C4", "timestamp": "2023-07-14T16:33:58", "stakeholder_type": "ngo", "full_text": "This will increase compliance burden without clear benefit to taxpayers", "stance": "oppose"},
    {"comment_id": "PS25035-B001-COM032", "bill_id": "PS25035-B001", "clause_referred": None, "timestamp": "2023-07-18T19:36:15", "stakeholder_type": "government_body", "full_text": "This will increase compliance burden without clear benefit to taxpayers We oppose this clause because it imposes disproportionate costs on small firms", "stance": "oppose"},
    {"comment_id": "PS25035-B001-COM043", "bill_id": "PS25035-B001", "clause_referred": None, "timestamp": "2023-07-13T13:56:45", "stakeholder_type": "government_body", "full_text": "Opposed: the penalty structure is too harsh and may hurt startups", "stance": "oppose"},
]

# Convert comments to a DataFrame for easy handling
df_comments = pd.DataFrame(comments_json)

# Function for sentiment analysis (using TextBlob as a proxy)
def get_sentiment_score(text):
    """Calculates a sentiment score from 0 (negative) to 1 (positive)"""
    # TextBlob's polarity is from -1 (negative) to 1 (positive)
    # We'll map this to a 0-1 range.
    polarity = TextBlob(text).sentiment.polarity
    return (polarity + 1) / 2.0

# Calculate sentiment for each comment
df_comments['sentiment_score'] = df_comments['full_text'].apply(get_sentiment_score)

# Group comments by clause_referred and calculate average sentiment
clause_sentiment = df_comments.groupby('clause_referred')['sentiment_score'].mean()
clause_stance_counts = df_comments.groupby('clause_referred')['stance'].value_counts().unstack(fill_value=0)
clause_comments_map = defaultdict(list)
for index, row in df_comments.iterrows():
    clause_comments_map[row['clause_referred']].append(row)

# ----------------------------------------------------------
# UI Components
# ----------------------------------------------------------

# Header Section
st.markdown("<h1 style='text-align: center;'>Public Consultation Analysis 📊</h1>", unsafe_allow_html=True)
st.markdown("<p style='text-align: center; font-style: italic;'>Insights on the Corporate Digital Disclosure and Accountability Bill</p>", unsafe_allow_html=True)

st.divider()

# Bill Overview
st.header("📜 Bill Overview")
bill = bill_json[0]
st.subheader(f"{bill['title']}")
st.markdown(f"**Ministry:** {bill['ministry']}")
st.markdown(f"**Published Date:** {bill['published_date']}")
st.markdown(f"**Jurisdiction:** {bill['jurisdiction']}")

st.info(f"**Summary:** {bill['summary']}")
st.markdown(f"**Expected Impact:** {bill['expected_impact']}")

st.divider()

# Clause-wise Analysis
st.header("⚖️ Clause-wise Analysis")
st.markdown("We've broken down the bill clause-by-clause to show you the public sentiment and key concerns.")

for clause in bill['clauses']:
    st.subheader(f"Clause {clause['clause_number']}: {clause['clause_text']}")
    
    col1, col2 = st.columns([1, 2])
    
    with col1:
        st.markdown(f"**Clause ID:** `{clause['clause_id']}`")
        st.markdown(f"**Keywords:** {', '.join(clause['keywords'])}")

        # Sentiment Score (with a "cool and groundbreaking" visual)
        clause_id = clause['clause_id']
        if clause_id in clause_sentiment:
            score = clause_sentiment[clause_id]
            st.markdown("### Public Sentiment Score")
            st.metric(label="Sentiment (0 = Negative, 1 = Positive)", value=f"{score:.2f}")
            
            # Using a gauge chart for a dynamic visual effect
            fig = go.Figure(go.Indicator(
                mode="gauge+number",
                value=score,
                domain={'x': [0, 1], 'y': [0, 1]},
                title={'text': "Average Sentiment", 'font': {'size': 18}},
                gauge={
                    'axis': {'range': [0, 1]},
                    'bar': {'color': "darkblue"},
                    'steps': [
                        {'range': [0, 0.4], 'color': 'lightcoral'},
                        {'range': [0.4, 0.6], 'color': 'lightgray'},
                        {'range': [0.6, 1.0], 'color': 'lightgreen'}],
                    'threshold': {
                        'line': {'color': "red", 'width': 4},
                        'thickness': 0.75,
                        'value': score}}))
            fig.update_layout(height=200, margin=dict(l=10, r=10, t=20, b=0))
            st.plotly_chart(fig, use_container_width=True)

    with col2:
        # Groundbreaking visualization: Radar Chart for Stance Distribution
        if clause_id in clause_stance_counts.index:
            st.markdown("### Stance Distribution")
            
            stances = clause_stance_counts.columns.tolist()
            values = clause_stance_counts.loc[clause_id].values.tolist()
            
            fig = go.Figure(data=go.Scatterpolar(
                r=values,
                theta=stances,
                fill='toself',
                name=f"Clause {clause['clause_number']}"
            ))

            fig.update_layout(
                polar=dict(
                    radialaxis=dict(visible=True, range=[0, max(values) + 1])
                ),
                height=300,
                margin=dict(l=40, r=40, t=40, b=40)
            )
            st.plotly_chart(fig, use_container_width=True)
    
    st.markdown("---")
    
    # Display individual comments for the clause
    with st.expander(f"View all {len(clause_comments_map[clause_id])} comments for Clause {clause['clause_number']}", expanded=False):
        for comment in clause_comments_map[clause_id]:
            st.markdown(f"**Commenter:** {comment['stakeholder_type']} | **Stance:** **`{comment['stance'].upper()}`**")
            st.markdown(f"_{comment['full_text']}_")
            st.markdown("---")

st.divider()

# Word Cloud & Summary Section
st.header("☁️ Word Cloud Analysis")

all_stances = df_comments['stance'].unique()
selected_stance = st.selectbox("Select a Stance to view its Word Cloud:", all_stances)

def get_word_cloud(stance):
    """Generates a word cloud for a given stance."""
    text = " ".join(df_comments[df_comments['stance'] == stance]['full_text'])
    wordcloud = WordCloud(width=800, height=400, background_color='white').generate(text)
    return wordcloud

# Generate and display the word cloud
wordcloud = get_word_cloud(selected_stance)
fig, ax = plt.subplots()
ax.imshow(wordcloud, interpolation='bilinear')
ax.axis("off")
st.pyplot(fig)

# Summarize the Word Cloud
st.markdown("### Summary of the Word Cloud")

if selected_stance == 'support':
    st.markdown("""
        **Vibe Check:** Positive & hopeful.
        **Key Phrases:** `reduce manual work`, `streamline reporting`, `improves transparency`, `compliance aasaan hogi` (compliance will be easy).
        **The Gist:** Supporters are all about making life easier for regulators and companies. They see the bill as a win for efficiency and transparency.
    """)
elif selected_stance == 'oppose':
    st.markdown("""
        **Vibe Check:** Negative & cautionary.
        **Key Phrases:** `disproportionate costs`, `hurt startups`, `compliance burden`, `too harsh`, `no clear benefit`.
        **The Gist:** Opponents are worried about the real-world impact. They feel the bill is too tough on small businesses and might create more hassle than it's worth.
    """)
elif selected_stance == 'amendment_proposed':
    st.markdown("""
        **Vibe Check:** Constructive & practical.
        **Key Phrases:** `amend`, `replace`, `propose`, `change`, `exempt`.
        **The Gist:** This group isn't against the bill, they just think it needs a few tweaks. They're focused on specific changes like extending timelines or capping penalties to make it fairer.
    """)
elif selected_stance == 'implementation_concern':
    st.markdown("""
        **Vibe Check:** Cautious & technical.
        **Key Phrases:** `practical challenge`, `registrar capacity`, `infeasible`, `vague`, `pii and data provenance`.
        **The Gist:** These commenters are looking at the fine print. They're raising red flags about whether the government has the resources to pull this off and if the technical details are clear enough.
    """)
elif selected_stance == 'clarification_requested':
    st.markdown("""
        **Vibe Check:** Confused & seeking clarity.
        **Key Phrases:** `clarify`, `kaunsa timeline`, `disclosures`, `triggered only after`.
        **The Gist:** They like the idea, but the details are fuzzy. They need specific answers on things like deadlines, the scope of the bill, and the exact conditions for penalties.
    """)