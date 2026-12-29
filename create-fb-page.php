<?php
/**
 * Create Facebook Page
 **/

$token = "REPLACE_TOKEN_AT_RUNTIME";
$full_name = "Migo Torez Kobe 2";

$postFields = [
    'method' => 'post',
    'pretty' => 'false',
    'format' => 'json',
    'server_timestamps' => 'true',
    'locale' => 'en_US',
    'purpose' => 'fetch',
    'fb_api_req_friendly_name' => '<<<FB_API_REQ_FRIENDLY_NAME>>>',
    'fb_api_caller_class' => 'graphservice',
    'client_doc_id' => '<<<CLIENT_DOC_ID>>>',
    'variables' => '<<<VARIABLES_JSON>>>',
    'fb_api_analytics_tags' => '["GraphServices"]',
    'client_trace_id' => '<<<CLIENT_TRACE_ID>>>',
];

$ch = curl_init();
curl_setopt($ch, CURLOPT_PROXY, "");
curl_setopt($ch, CURLOPT_NOPROXY, "*");
curl_setopt($ch, CURLOPT_HTTP_VERSION, CURL_HTTP_VERSION_2_0);
curl_setopt($ch, CURLOPT_IPRESOLVE, CURL_IPRESOLVE_V4);
curl_setopt($ch, CURLOPT_SSLVERSION, CURL_SSLVERSION_TLSv1_2);
curl_setopt($ch, CURLOPT_VERBOSE, true);
curl_setopt($ch, CURLOPT_ENCODING, "");
curl_setopt($ch, CURLOPT_SSL_VERIFYPEER, FALSE);
curl_setopt($ch, CURLOPT_SSL_VERIFYHOST, FALSE);
curl_setopt($ch, CURLOPT_RETURNTRANSFER, TRUE);
curl_setopt($ch, CURLOPT_FOLLOWLOCATION, TRUE);
curl_setopt($ch, CURLOPT_TIMEOUT, 0);
curl_setopt($ch, CURLOPT_CONNECTTIMEOUT, 0);
curl_setopt($ch, CURLOPT_COOKIEJAR, "");
curl_setopt($ch, CURLOPT_COOKIEFILE, "");
curl_setopt($ch, CURLOPT_HTTPHEADER, [
    'x-fb-request-analytics-tags: {"network_tags":["graphservice"]}',
    'x-fb-ta-logging-ids: graphql:' . $postFields['client_trace_id'],
    'x-fb-rmd: state=URL_ELIGIBLE',
    'x-fb-sim-hni: 31016',
    'x-fb-net-hni: 31016',
    'authorization: OAuth '.$token,
    'x-graphql-request-purpose: fetch',
    'user-agent: [FBAN/FB4A;FBAV/417.0.0.3.75;FBBV/452367812;FBDM/{density=440,width=1080,height=2340};FBLC/en_US;FBRV/0;FBCR/;FBMF/samsung;FBBD/samsung;FBPN/com.facebook.katana;FBDV/SM-A235F;FBSV/14;FBOP/1;FBCA/arm64-v8a:;]',
    'content-type: application/x-www-form-urlencoded',
    'x-fb-connection-type: WIFI',
    'x-fb-background-state: 1',
    'x-fb-friendly-name: ' . $postFields['fb_api_req_friendly_name'],
    'x-graphql-client-library: graphservice',
    'x-fb-privacy-context: 364329847234729',
    'content-encoding: ',
    'x-fb-device-group: 3543',
    'x-tigon-is-retry: False',
    'priority: u=3,i',
    'accept-encoding: ',
    'x-fb-http-engine: Liger',
    'x-fb-client-ip: True',
    'x-fb-server-cluster: True',
]);

curl_setopt($ch, CURLOPT_POST, TRUE);
curl_setopt($ch, CURLOPT_POSTFIELDS, http_build_query($postFields));
curl_setopt($ch, CURLOPT_URL, "https://graph.facebook.com/graphql");
$response = curl_exec($ch);
if (false === $response) {
    if (curl_errno($ch)) {
        echo 'Curl error: ' . curl_error($ch);
    }
    die("error, curl_exec failed");
}
var_dump($response); exit;
$successRes = json_decode($response)->data->fb_bloks_action;
if (strpos($successRes, 'Cannot create Page: Y') !== false) {
    echo "Failed to create page!<br>".$successRes;
} else {
    echo "Page created successfully!";
}
?>
