(function () {
  const STORAGE_KEY = 'cc_lang';

  const EN_TO_TE = {
    // Brand & Navigation
    'CivicConnect': 'సివిక్‌కనెక్ట్',
    'Your Voice. Your Community. Your Change.': 'మీ గొంతు. మీ సమాజం. మీ మార్పు.',
    'Home': 'హోమ్',
    'About': 'గురించి',
    'Citizen Login': 'పౌర లాగిన్',
    'Register': 'నమోదు',
    'Admin Portal': 'అడ్మిన్ పోర్టల్',
    'Report Problem': 'సమస్యను నివేదించండి',
    'Dashboard': 'డాష్‌బోర్డ్',
    'My Complaints': 'నా ఫిర్యాదులు',
    'Profile': 'ప్రొఫైల్',
    'Logout': 'లాగౌట్',
    'Admin': 'అడ్మిన్',
    'Complaints': 'ఫిర్యాదులు',
    'Citizens': 'పౌరులు',

    // Footer
    'A centralized public problem tracking system connecting citizens and local administrators to foster responsive governance, accountability, and community development.':
      'ప్రజా సమస్యల తక్షణ పరిష్కారం, జవాబుదారీతనం మరియు సమాజ అభివృద్ధి కోసం పౌరులను మరియు స్థానిక అధికారులను కలిపే కేంద్రీకృత ప్రజా సమస్యల ట్రాకింగ్ వ్యవస్థ.',
    'Platform Navigation': 'ప్లాట్‌ఫారమ్ నావిగేషన్',
    'Home Page': 'హోమ్ పేజీ',
    'About Project': 'ప్రాజెక్ట్ గురించి',
    'Citizen Registration': 'పౌర నమోదు',
    'Administrator Portal': 'అడ్మినిస్ట్రేటర్ పోర్టల్',
    'Public Categories': 'ప్రజా సమస్యల విభాగాలు',
    'Water Supply Issues': 'నీటి సరఫరా సమస్యలు',
    'Empowering communities through transparent problem resolution.':
      'పారదర్శక సమస్య పరిష్కారం ద్వారా సమాజాలకు సాధికారత.',

    // Categories
    'Road Damage': 'రోడ్డు నష్టం',
    'Garbage Management': 'చెత్త నిర్వహణ',
    'Drainage Problems': 'డ్రైనేజీ సమస్యలు',
    'Streetlight Problems': 'వీధి దీపాల సమస్యలు',
    'Water Supply Problems': 'నీటి సరఫరా సమస్యలు',
    'Public Cleanliness': 'ప్రజా పరిశుభ్రత',
    'Public Infrastructure': 'ప్రజా మౌలిక సదుపాయాలు',
    'Other Public Problems': 'ఇతర ప్రజా సమస్యలు',

    // Statuses & Priorities
    'Submitted': 'సమర్పించబడింది',
    'Verified': 'ధృవీకరించబడింది',
    'In Progress': 'పురోగతిలో ఉంది',
    'Resolved': 'పరిష్కరించబడింది',
    'Rejected': 'తిరస్కరించబడింది',
    'Low': 'తక్కువ',
    'Medium': 'మధ్యస్థం',
    'High': 'ఎక్కువ',
    'Urgent': 'అత్యవసరం',

    // Index / Homepage
    'CivicConnect – Public Problem Tracking System': 'సివిక్‌కనెక్ట్ – ప్రజా సమస్యల ట్రాకింగ్ వ్యవస్థ',
    'An open, centralized platform designed to help citizens report civic issues in villages, towns, and local communities. Submit complaints with photographs, monitor real-time progress, and hold administrators accountable.':
      'గ్రామాలు, పట్టణాలు మరియు స్థానిక ప్రాంతాల్లోని ప్రజా సమస్యలను పౌరులు నివేదించడానికి రూపొందించిన కేంద్రీకృత వేదిక. ఫోటోలతో ఫిర్యాదులు సమర్పించండి, పురోగతిని నిజ సమయంలో ట్రాక్ చేయండి.',
    'Report a Problem': 'సమస్యను నివేదించండి',
    'Go to Dashboard': 'డాష్‌బోర్డ్‌కు వెళ్లండి',
    'Administrator Dashboard': 'అడ్మినిస్ట్రేటర్ డాష్‌బోర్డ్',
    'Manage Complaints': 'ఫిర్యాదులను నిర్వహించండి',
    'Total Complaints Reported': 'మొత్తం ఫిర్యాదులు',
    'Problems Resolved': 'పరిష్కరించిన సమస్యలు',
    'Currently In Progress': 'ప్రస్తుతం పురోగతిలో ఉన్నవి',
    'Registered Citizens': 'నమోదైన పౌరులు',
    'How CivicConnect Works': 'సివిక్‌కనెక్ట్ ఎలా పనిచేస్తుంది',
    'Spot & Document': 'సమస్యను గుర్తించి ఫోటో తీయండి',
    'Identify a public problem in your locality such as potholes, garbage piles, or broken lights, and capture a photograph.':
      'మీ ప్రాంతంలో గుంతలు, చెత్త కుప్పలు లేదా పనిచేయని వీధి దీపాలు వంటి ప్రజా సమస్యలను గుర్తించి ఫోటో తీయండి.',
    'Submit Complaint': 'ఫిర్యాదు సమర్పించండి',
    'Select category, provide precise location details, write a concise description, upload the photograph, and receive a unique Tracking ID.':
      'విభాగాన్ని ఎంచుకుని, ఖచ్చితమైన స్థలం వివరాలు మరియు వివరణను వ్రాసి ఫోటోను అప్‌లోడ్ చేయండి మరియు ప్రత్యేక ట్రాకింగ్ ID పొందండి.',
    'Administrative Action': 'అధికారుల చర్య',
    'Authorized local administrators review the complaint, verify its authenticity, assign urgency priority, and dispatch work orders.':
      'అధికారిక స్థానిక అధికారులు ఫిర్యాదును సమీక్షించి, ధృవీకరించి, ప్రాధాన్యతను కేటాయించి పరిష్కార చర్యలు తీసుకుంటారు.',
    'Resolution & Tracking': 'పరిష్కారం & ట్రాకింగ్',
    'Track your complaint through each phase from verification to resolution with official administrator remarks and full history logs.':
      'ధృవీకరణ నుండి పరిష్కారం వరకు ప్రతి దశలో అధికారుల వ్యాఖ్యలు మరియు పూర్తి చరిత్రతో మీ ఫిర్యాదును ట్రాక్ చేయండి.',
    'Supported Public Problem Categories': 'మద్దతు ఉన్న ప్రజా సమస్యల విభాగాలు',
    'CivicConnect organizes community issues across eight key civic sectors.':
      'సివిక్‌కనెక్ట్ సమాజ సమస్యలను ఎనిమిది ప్రధాన విభాగాలుగా వర్గీకరిస్తుంది.',
    'Recent Public Submissions': 'ఇటీవలి ప్రజా ఫిర్యాదులు',
    'View My Complaints': 'నా ఫిర్యాదులను చూడండి',
    'Complaint ID': 'ఫిర్యాదు ID',
    'Title': 'శీర్షిక',
    'Category': 'విభాగం',
    'Location': 'స్థలం',
    'Status': 'స్థితి',
    'Submitted On': 'సమర్పించిన తేదీ',
    'Action': 'చర్య',
    'View': 'చూడండి',
    'Login to View': 'చూడటానికి లాగిన్ అవ్వండి',

    // Auth Pages (Register / Login / Admin Login)
    'Create an account to report and track public community issues':
      'ప్రజా సమస్యలను నివేదించడానికి మరియు ట్రాక్ చేయడానికి ఖాతాను సృష్టించండి',
    'Full Name': 'పూర్తి పేరు',
    'Email Address': 'ఇమెయిల్ చిరునామా',
    'Phone Number': 'ఫోన్ నంబర్',
    'Password': 'పాస్‌వర్డ్',
    'Confirm Password': 'పాస్‌వర్డ్‌ను నిర్ధారించండి',
    'Create Citizen Account': 'పౌర ఖాతాను సృష్టించండి',
    'Already have a citizen account?': 'ఇప్పటికే పౌర ఖాతా ఉందా?',
    'Log in here': 'ఇక్కడ లాగిన్ అవ్వండి',
    'Access your personal dashboard and submitted complaints':
      'మీ వ్యక్తిగత డాష్‌బోర్డ్ మరియు సమర్పించిన ఫిర్యాదులను చూడండి',
    'Log In': 'లాగిన్',
    'New citizen?': 'కొత్త పౌరుడా?',
    'Create an account here': 'ఇక్కడ ఖాతాను సృష్టించండి',
    'Authorized Official?': 'అధికారిక అధినేతనా?',
    'Authorized Local Administration Access': 'అధీకృత స్థానిక పరిపాలనా ప్రవేశం',
    'Notice:': 'గమనిక:',
    'This console is restricted to verified community administrators. Public registration is not permitted.':
      'ఈ కన్సోల్ ధృవీకరించబడిన అడ్మినిస్ట్రేటర్లకు మాత్రమే పరిమితం. పబ్లిక్ నమోదు అనుమతించబడదు.',
    'Administrator Email': 'అడ్మినిస్ట్రేటర్ ఇమెయిల్',
    'Security Password': 'భద్రతా పాస్‌వర్డ్',
    'Authenticate Administrator': 'అడ్మినిస్ట్రేటర్ లాగిన్',
    'Are you a citizen?': 'మీరు పౌరుడా?',

    // Citizen Dashboard & My Complaints
    'Citizen Dashboard': 'పౌర డాష్‌బోర్డ్',
    '+ Report a Problem': '+ సమస్యను నివేదించండి',
    'Total Complaints': 'మొత్తం ఫిర్యాదులు',
    'Submitted / Pending': 'సమర్పించబడింది / పెండింగ్',
    'Recent Complaints Submitted by You': 'మీరు ఇటీవల సమర్పించిన ఫిర్యాదులు',
    'View All My Complaints': 'నా అన్ని ఫిర్యాదులను చూడండి',
    'Submission Date': 'సమర్పణ తేదీ',
    'View Details': 'వివరాలను చూడండి',
    'No complaints submitted yet': 'ఇంకా ఫిర్యాదులు సమర్పించబడలేదు',
    "You haven't reported any public issues in your community yet.":
      'మీరు మీ ప్రాంతంలోని ఏ ప్రజా సమస్యలను ఇంకా నివేదించలేదు.',
    'Report a Problem Now': 'ఇప్పుడే సమస్యను నివేదించండి',
    'My Submitted Complaints': 'నేను సమర్పించిన ఫిర్యాదులు',
    'Track the resolution status and history of all issues you have reported':
      'మీరు నివేదించిన అన్ని సమస్యల పరిష్కార స్థితి మరియు చరిత్రను ట్రాక్ చేయండి',
    '+ Report New Problem': '+ కొత్త సమస్యను నివేదించండి',
    'Search': 'శోధించండి',
    'All Statuses': 'అన్ని స్థితులు',
    'All Categories': 'అన్ని విభాగాలు',
    'Filter': 'ఫిల్టర్',
    'Reset': 'రీసెట్',
    'Priority': 'ప్రాధాన్యత',
    'Date Reported': 'నివేదించిన తేదీ',
    'Track Progress': 'పురోగతిని ట్రాక్ చేయండి',
    'No complaints match your query': 'మీ శోధనకు సరిపోయే ఫిర్యాదులు లేవు',
    'Try adjusting your search criteria or report a new problem.':
      'మీ శోధన ప్రమాణాలను మార్చండి లేదా కొత్త సమస్యను నివేదించండి.',

    // Submit Complaint
    'Report a Public Problem': 'ప్రజా సమస్యను నివేదించండి',
    'Submit details of infrastructure or sanitation issues in your locality':
      'మీ ప్రాంతంలోని మౌలిక సదుపాయాలు లేదా పారిశుద్ధ్య సమస్యల వివరాలను సమర్పించండి',
    '← Back to Dashboard': '← డాష్‌బోర్డ్‌కు తిరిగి వెళ్లండి',
    'Complaint Submission Form': 'ఫిర్యాదు సమర్పణ ఫారమ్',
    'Complaint Title': 'ఫిర్యాదు శీర్షిక',
    'Provide a concise, specific headline describing the issue.':
      'సమస్యను వివరించే స్పష్టమైన, సంక్షిప్త శీర్షికను ఇవ్వండి.',
    'Problem Category': 'సమస్య విభాగం',
    '-- Select Problem Category --': '-- సమస్య విభాగాన్ని ఎంచుకోండి --',
    'Choose the classification that best represents the grievance.':
      'మీ సమస్యకు సరిపోయే విభాగాన్ని ఎంచుకోండి.',
    'Precise Location & Landmark': 'ఖచ్చితమైన స్థలం & గుర్తు',
    'Include village/town name, street/ward number, and nearby recognizable landmarks.':
      'గ్రామం/పట్టణం పేరు, వీధి/వార్డు సంఖ్య మరియు సమీపంలోని గుర్తులను చేర్చండి.',
    'Detailed Description': 'వివరమైన వివరణ',
    'Accurate descriptions help local administrators verify and prioritize the issue.':
      'ఖచ్చితమైన వివరణలు అధికారులు సమస్యను ధృవీకరించడానికి మరియు ప్రాధాన్యత ఇవ్వడానికి సహాయపడతాయి.',
    'Photograph of Problem (Optional)': 'సమస్య ఫోటో (ఐచ్ఛికం)',
    'Accepted formats: JPG, JPEG, PNG. Maximum allowed size: 10MB.':
      'అంగీకరించబడే ఫార్మాట్లు: JPG, JPEG, PNG. గరిష్ట పరిమాణం: 10MB.',
    'Photograph Preview:': 'ఫోటో ప్రివ్యూ:',
    'Submit Public Complaint': 'ప్రజా ఫిర్యాదును సమర్పించండి',
    'Cancel': 'రద్దు చేయండి',

    // Complaint Details
    '← Back to Complaints List': '← ఫిర్యాదుల జాబితాకు తిరిగి వెళ్లండి',
    '← Back to My Complaints': '← నా ఫిర్యాదులకు తిరిగి వెళ్లండి',
    'Category:': 'విభాగం:',
    'Location:': 'స్థలం:',
    'Priority Level:': 'ప్రాధాన్యత స్థాయి:',
    'Last Updated:': 'చివరిగా నవీకరించబడింది:',
    'Problem Description': 'సమస్య వివరణ',
    'Submitted Photograph': 'సమర్పించిన ఫోటో',
    'Click image to inspect in full resolution.': 'పూర్తి పరిమాణంలో చూడటానికి చిత్రంపై క్లిక్ చేయండి.',
    'Tracking Progress & Audit History': 'పురోగతి ట్రాకింగ్ & చరిత్ర',
    'Administrator': 'అడ్మినిస్ట్రేటర్',
    'Citizen': 'పౌరుడు',
    'Initial Status:': 'ప్రారంభ స్థితి:',
    'Status transitioned:': 'స్థితి మార్పు:',
    'Complaint submitted by citizen.': 'పౌరుడు ఫిర్యాదును సమర్పించారు.',
    'No timeline history recorded yet.': 'ఇంకా టైమ్‌లైన్ చరిత్ర నమోదు కాలేదు.',
    'Administrator Controls': 'అడ్మినిస్ట్రేటర్ నియంత్రణలు',
    'Update Status': 'స్థితిని నవీకరించండి',
    'Assign Priority': 'ప్రాధాన్యతను కేటాయించండి',
    'Administrative Remarks': 'అధికారుల వ్యాఖ్యలు',
    'Remarks are publicly visible to the citizen on their tracking timeline.':
      'ఈ వ్యాఖ్యలు పౌరుడికి వారి ట్రాకింగ్ టైమ్‌లైన్‌లో కనిపిస్తాయి.',
    'Save Status & Remarks': 'స్థితి & వ్యాఖ్యలను సేవ్ చేయండి',
    'Citizen Details': 'పౌరుడి వివరాలు',
    'Name:': 'పేరు:',
    'Email:': 'ఇమెయిల్:',
    'Phone:': 'ఫోన్:',

    // Profile
    'User Profile': 'వినియోగదారు ప్రొఫైల్',
    'Manage your account information and security credentials':
      'మీ ఖాతా సమాచారం మరియు భద్రతా వివరాలను నిర్వహించండి',
    'Personal Information': 'వ్యక్తిగత సమాచారం',
    'Email address is your unique system identifier and cannot be altered.':
      'ఇమెయిల్ చిరునామా మీ ప్రత్యేక గుర్తింపు; దీనిని మార్చలేము.',
    'Role Designation': 'పాత్ర హోదా',
    'Member Since': 'సభ్యత్వం ప్రారంభం',
    'Update Profile': 'ప్రొఫైల్ నవీకరించండి',
    'Change Password': 'పాస్‌వర్డ్ మార్చండి',
    'Current Password': 'ప్రస్తుత పాస్‌వర్డ్',
    'New Password': 'కొత్త పాస్‌వర్డ్',
    'Confirm New Password': 'కొత్త పాస్‌వర్డ్‌ను నిర్ధారించండి',
    'Update Password': 'పాస్‌వర్డ్‌ను నవీకరించండి',

    // Admin Dashboard, Manage Complaints, Citizens
    'Civic grievance management console and real-time community statistics':
      'ప్రజా సమస్యల నిర్వహణ కన్సోల్ మరియు నిజ సమయ గణాంకాలు',
    'View Citizens': 'పౌరులను చూడండి',
    'New / Submitted': 'కొత్తవి / సమర్పించినవి',
    'Recent Community Complaints': 'ఇటీవలి సమాజ ఫిర్యాదులు',
    'View All Complaints': 'అన్ని ఫిర్యాదులను చూడండి',
    'ID': 'ID',
    'Review': 'సమీక్షించండి',
    'The system is clean. No active issues reported.': 'ప్రస్తుతం క్రియాశీల సమస్యలు ఏవీ నమోదు కాలేదు.',
    'Complaints by Category': 'విభాగాల వారీగా ఫిర్యాదులు',
    'Count': 'సంఖ్య',
    'No category distribution data available.': 'విభాగాల డేటా అందుబాటులో లేదు.',
    'Administrative Actions': 'పరిపాలనా చర్యలు',
    'Review New Submissions': 'కొత్త ఫిర్యాదులను సమీక్షించండి',
    'Monitor In-Progress Works': 'పురోగతిలో ఉన్న పనులను పర్యవేక్షించండి',
    'Registered Citizens Directory': 'నమోదైన పౌరుల జాబితా',
    'Manage Public Complaints': 'ప్రజా ఫిర్యాదులను నిర్వహించండి',
    'Verify, prioritize, update progress, and record remarks on civic grievances':
      'ఫిర్యాదులను ధృవీకరించండి, ప్రాధాన్యత ఇవ్వండి మరియు వ్యాఖ్యలను నమోదు చేయండి',
    '← Dashboard': '← డాష్‌బోర్డ్',
    'All': 'అన్నీ',
    'Date': 'తేదీ',
    'Submitted Date': 'సమర్పించిన తేదీ',
    'Manage': 'నిర్వహించండి',
    'No complaints found': 'ఫిర్యాదులు కనుగొనబడలేదు',
    'No complaints match the selected filter criteria.': 'ఎంచుకున్న ఫిల్టర్లకు సరిపోయే ఫిర్యాదులు లేవు.',
    'Directory of community members registered on CivicConnect':
      'సివిక్‌కనెక్ట్‌లో నమోదైన సమాజ సభ్యుల జాబితా',
    'Search Citizens': 'పౌరులను శోధించండి',
    'Citizen ID': 'పౌర ID',
    'Joined Date': 'చేరిన తేదీ',
    'No citizens found': 'పౌరులు కనుగొనబడలేదు',
    'No registered citizen accounts match your search terms.': 'మీ శోధనకు సరిపోయే పౌర ఖాతాలు లేవు.',

    // About Page
    'About CivicConnect': 'సివిక్‌కనెక్ట్ గురించి',
    'Project Overview & Background': 'ప్రాజెక్ట్ అవలోకనం & నేపథ్యం',
    'CivicConnect is a centralized civic platform aimed at bridging the communication gap between citizens and local governance administrators. Across villages, semi-urban towns, and municipal communities, residents routinely encounter daily civic problems that disrupt community health, transportation, and safety.':
      'సివిక్‌కనెక్ట్ అనేది పౌరులు మరియు స్థానిక పరిపాలన అధికారుల మధ్య కమ్యూనికేషన్ అంతరాన్ని తగ్గించడానికి రూపొందించిన కేంద్రీకృత ప్రజా వేదిక. గ్రామాలు, పట్టణాలు మరియు మున్సిపల్ ప్రాంతాల్లో ప్రజలు ఎదుర్కొనే రోజువారీ ప్రజా సమస్యలను పరిష్కరించడంలో ఇది సహాయపడుతుంది.',
    'Problem Statement': 'సమస్య వివరణ',
    'Core Objectives': 'ప్రధాన లక్ష్యాలు',
    'Technical Architecture & Governance Roles': 'సాంకేతిక నిర్మాణం & పాత్రలు',
    'Frontend Engineering': 'ఫ్రంట్‌ఎండ్ ఇంజనీరింగ్',
    'Backend Architecture': 'బ్యాక్‌ఎండ్ నిర్మాణం',
    'Relational Database': 'రిలేషనల్ డేటాబేస్',

    // Error Pages
    'Access Forbidden': 'ప్రవేశం నిషేధించబడింది',
    'Return to Home': 'హోమ్‌కు తిరిగి వెళ్లండి',
    'My Dashboard': 'నా డాష్‌బోర్డ్',
    'Page Not Found': 'పేజీ కనుగొనబడలేదు',
    'Internal Server Error': 'అంతర్గత సర్వర్ లోపం',

    // Common Flash Messages
    'Please log in to access this page.': 'ఈ పేజీని చూడటానికి దయచేసి లాగిన్ అవ్వండి.',
    'Please log in as a citizen to access this page.': 'ఈ పేజీని చూడటానికి దయచేసి పౌరుడిగా లాగిన్ అవ్వండి.',
    'Access restricted to citizens.': 'పౌరులకు మాత్రమే అనుమతి ఉంది.',
    'Administrator login required.': 'అడ్మినిస్ట్రేటర్ లాగిన్ అవసరం.',
    'Access restricted to administrators.': 'అడ్మినిస్ట్రేటర్లకు మాత్రమే అనుమతి ఉంది.',
    'All fields are required.': 'అన్ని ఫీల్డ్‌లు తప్పనిసరి.',
    'Password must be at least 6 characters long.': 'పాస్‌వర్డ్ కనీసం 6 అక్షరాలు ఉండాలి.',
    'Passwords do not match.': 'పాస్‌వర్డ్‌లు సరిపోలడం లేదు.',
    'An account with this email already exists.': 'ఈ ఇమెయిల్‌తో ఖాతా ఇప్పటికే ఉంది.',
    'Registration successful. You can now log in.': 'నమోదు విజయవంతమైంది. ఇప్పుడు మీరు లాగిన్ అవ్వవచ్చు.',
    'Please enter both email and password.': 'దయచేసి ఇమెయిల్ మరియు పాస్‌వర్డ్ రెండింటినీ నమోదు చేయండి.',
    'Invalid citizen credentials or account not found.': 'తప్పు పౌర వివరాలు లేదా ఖాతా కనుగొనబడలేదు.',
    'Invalid administrator credentials or unauthorized account.': 'తప్పు అడ్మినిస్ట్రేటర్ వివరాలు లేదా అనధికార ఖాతా.',
    'You have been logged out securely.': 'మీరు సురక్షితంగా లాగౌట్ అయ్యారు.',
    'Please fill in all required fields.': 'దయచేసి అన్ని తప్పనిసరి ఫీల్డ్‌లను పూరించండి.',
    'Profile information updated successfully.': 'ప్రొఫైల్ సమాచారం విజయవంతంగా నవీకరించబడింది.',
    'Password changed successfully.': 'పాస్‌వర్డ్ విజయవంతంగా మార్చబడింది.',
    'Current password is incorrect.': 'ప్రస్తుత పాస్‌వర్డ్ తప్పుగా ఉంది.',
    'Your form session expired or could not be verified. Please try again.':
      'మీ ఫారమ్ సెషన్ గడువు ముగిసింది. దయచేసి మళ్లీ ప్రయత్నించండి.'
  };

  const PLACEHOLDER_TE = {
    'e.g. Ramesh Kumar': 'ఉదా. రమేష్ కుమార్',
    'e.g. ramesh@example.com': 'ఉదా. ramesh@example.com',
    'e.g. 9876543210': 'ఉదా. 9876543210',
    'Minimum 6 characters': 'కనీసం 6 అక్షరాలు',
    'Re-enter your password': 'మీ పాస్‌వర్డ్‌ను మళ్లీ నమోదు చేయండి',
    'Enter your registered email': 'మీ నమోదిత ఇమెయిల్ నమోదు చేయండి',
    'Enter your account password': 'మీ ఖాతా పాస్‌వర్డ్ నమోదు చేయండి',
    'Enter administrator password': 'అడ్మినిస్ట్రేటర్ పాస్‌వర్డ్ నమోదు చేయండి',
    'e.g. Deep pothole near High School main gate': 'ఉదా. హైస్కూల్ ప్రధాన ద్వారం వద్ద పెద్ద గుంత',
    'e.g. Main Bazaar Road, Opposite Panchayati Office, Ward 4': 'ఉదా. మెయిన్ బజార్ రోడ్, పంచాయతీ ఆఫీసు ఎదురుగా, వార్డు 4',
    'Explain the severity, how long the issue has persisted, and any immediate danger or disruption to residents...':
      'సమస్య తీవ్రత, ఎంతకాలంగా ఉంది మరియు స్థానికులకు కలిగే ఇబ్బందులను వివరించండి...',
    'ID, title, location...': 'ID, శీర్షిక, స్థలం...',
    'ID, title, citizen, location...': 'ID, శీర్షిక, పౌరుడు, స్థలం...',
    'Search by name, email, or phone number...': 'పేరు, ఇమెయిల్ లేదా ఫోన్ నంబర్ ద్వారా శోధించండి...',
    'Enter current password': 'ప్రస్తుత పాస్‌వర్డ్ నమోదు చేయండి',
    'Re-enter new password': 'కొత్త పాస్‌వర్డ్ మళ్లీ నమోదు చేయండి',
    'Detail verification findings, contractor assignments, or resolution specifics...':
      'ధృవీకరణ వివరాలు, పనుల కేటాయింపు లేదా పరిష్కార వివరాలను వ్రాయండి...'
  };

  const origText = new WeakMap();
  const origPlaceholder = new WeakMap();
  let origTitle = null;

  function translateDynamicString(str) {
    if (EN_TO_TE[str]) return EN_TO_TE[str];

    let m = str.match(/^Welcome, (.+)\. Manage and track your submitted public complaints\.$/);
    if (m) return `స్వాగతం, ${m[1]}. మీరు సమర్పించిన ప్రజా ఫిర్యాదులను నిర్వహించి ట్రాక్ చేయండి.`;

    m = str.match(/^Welcome back, (.+)!$/);
    if (m) return `తిరిగి స్వాగతం, ${m[1]}!`;

    m = str.match(/^Administrator authenticated\. Welcome, (.+)!$/);
    if (m) return `అడ్మినిస్ట్రేటర్ లాగిన్ విజయవంతం. స్వాగతం, ${m[1]}!`;

    m = str.match(/^Complaint (CC-[A-Z0-9-]+)$/);
    if (m) return `ఫిర్యాదు ${m[1]}`;

    m = str.match(/^Complaint (CC-[A-Z0-9-]+) submitted successfully\.$/);
    if (m) return `ఫిర్యాదు ${m[1]} విజయవంతంగా సమర్పించబడింది.`;

    m = str.match(/^Complaint (CC-[A-Z0-9-]+) updated successfully to status "(.+)"\.$/);
    if (m) return `ఫిర్యాదు ${m[1]} స్థితి "${EN_TO_TE[m[2]] || m[2]}" కు విజయవంతంగా నవీకరించబడింది.`;

    m = str.match(/^Submitted on (.+)$/);
    if (m) return `సమర్పించిన తేదీ: ${m[1]}`;

    m = str.match(/^© (\d{4}) CivicConnect – Public Problem Tracking System\. All rights reserved\.$/);
    if (m) return `© ${m[1]} సివిక్‌కనెక్ట్ – ప్రజా సమస్యల ట్రాకింగ్ వ్యవస్థ. అన్ని హక్కులు ప్రత్యేకించబడినవి.`;

    return null;
  }

  function walkAndApply(lang) {
    if (origTitle === null) {
      origTitle = document.title;
    }
    if (lang === 'te') {
      document.documentElement.lang = 'te';
      if (EN_TO_TE[origTitle]) {
        document.title = EN_TO_TE[origTitle];
      } else {
        const cm = origTitle.match(/^Complaint (CC-[A-Z0-9-]+) – CivicConnect$/);
        if (cm) document.title = `ఫిర్యాదు ${cm[1]} – సివిక్‌కనెక్ట్`;
      }
    } else {
      document.documentElement.lang = 'en';
      document.title = origTitle;
    }

    const walker = document.createTreeWalker(document.body, NodeFilter.SHOW_TEXT, {
      acceptNode: function (node) {
        if (!node.parentElement) return NodeFilter.FILTER_REJECT;
        const tag = node.parentElement.tagName;
        if (tag === 'SCRIPT' || tag === 'STYLE' || tag === 'TEXTAREA') {
          return NodeFilter.FILTER_REJECT;
        }
        if (node.parentElement.closest('.lang-switcher')) {
          return NodeFilter.FILTER_REJECT;
        }
        return NodeFilter.FILTER_ACCEPT;
      }
    });

    const nodes = [];
    let current;
    while ((current = walker.nextNode())) {
      nodes.push(current);
    }

    nodes.forEach(function (node) {
      if (!origText.has(node)) {
        origText.set(node, node.nodeValue);
      }
      const raw = origText.get(node);
      if (lang === 'en') {
        if (node.nodeValue !== raw) node.nodeValue = raw;
        return;
      }
      const trimmed = raw.replace(/\s+/g, ' ').trim();
      if (!trimmed) return;
      const translated = translateDynamicString(trimmed);
      if (translated) {
        const leading = raw.match(/^\s*/)[0];
        const trailing = raw.match(/\s*$/)[0];
        node.nodeValue = leading + translated + trailing;
      }
    });

    const fields = document.querySelectorAll('input[placeholder], textarea[placeholder]');
    fields.forEach(function (el) {
      if (!origPlaceholder.has(el)) {
        origPlaceholder.set(el, el.getAttribute('placeholder'));
      }
      const orig = origPlaceholder.get(el);
      if (lang === 'en') {
        el.setAttribute('placeholder', orig);
      } else if (PLACEHOLDER_TE[orig]) {
        el.setAttribute('placeholder', PLACEHOLDER_TE[orig]);
      }
    });

    document.querySelectorAll('.lang-btn').forEach(function (btn) {
      btn.classList.toggle('active', btn.dataset.lang === lang);
    });
  }

  function setLanguage(lang) {
    const normalized = lang === 'te' ? 'te' : 'en';
    try {
      localStorage.setItem(STORAGE_KEY, normalized);
    } catch (e) {}
    walkAndApply(normalized);
  }

  document.addEventListener('DOMContentLoaded', function () {
    let saved = 'en';
    try {
      saved = localStorage.getItem(STORAGE_KEY) || 'en';
    } catch (e) {}

    document.querySelectorAll('.lang-btn').forEach(function (btn) {
      btn.addEventListener('click', function () {
        setLanguage(btn.dataset.lang);
      });
    });

    if (saved === 'te') {
      walkAndApply('te');
    } else {
      document.querySelectorAll('.lang-btn').forEach(function (btn) {
        btn.classList.toggle('active', btn.dataset.lang === 'en');
      });
    }
  });
})();
