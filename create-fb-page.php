<?php
/**
 * Create Facebook Page — KHYRIA
 * Bloks values from tuberboy/facebook (create-fb-page.php).
 * $token, $full_name and 'client_trace_id' are patched by fb_vault.py per request.
 **/

$token = "REPLACE_TOKEN_AT_RUNTIME";
$full_name = "KHYRIA Page";

$postFields = [
    'method' => 'post',
    'pretty' => 'false',
    'format' => 'json',
    'server_timestamps' => 'true',
    'locale' => 'en_US',
    'purpose' => 'fetch',
    'fb_api_req_friendly_name' => 'FbBloksActionRootQuery-com.bloks.www.additional.profile.plus.creation.action.category.submit',
    'fb_api_caller_class' => 'graphservice',
    'client_doc_id' => '11994080423068421059028841356',
    'variables' => '{"params":{"params":"{\\"params\\":\\"{\\\\\\"client_input_params\\\\\\":{\\\\\\"cp_upsell_declined\\\\\\":0,\\\\\\"category_ids\\\\\\":[\\\\\\"2214\\\\\\"],\\\\\\"profile_plus_id\\\\\\":\\\\\\"0\\\\\\",\\\\\\"page_id\\\\\\":\\\\\\"0\\\\\\"},\\\\\\"server_params\\\\\\":{\\\\\\"INTERNAL__latency_qpl_instance_id\\\\\\":40168896100127,\\\\\\"screen\\\\\\":\\\\\\"category\\\\\\",\\\\\\"referrer\\\\\\":\\\\\\"pages_tab_launch_point\\\\\\",\\\\\\"name\\\\\\":\\\\\\"'.$full_name.'\\\\\\",\\\\\\"creation_source\\\\\\":\\\\\\"android\\\\\\",\\\\\\"INTERNAL__latency_qpl_marker_id\\\\\\":36707139,\\\\\\"variant\\\\\\":5}}\\"}","bloks_versioning_id":"c3cc18230235472b54176a5922f9b91d291342c3a276e2644dbdb9760b96deec","app_id":"com.bloks.www.additional.profile.plus.creation.action.category.submit"},"scale":"1.5","nt_context":{"styles_id":"e6c6f61b7a86cdf3fa2eaaffa982fbd1","using_white_navbar":true,"pixel_ratio":1.5,"is_push_on":true,"bloks_version":"c3cc18230235472b54176a5922f9b91d291342c3a276e2644dbdb9760b96deec"}}',
    'fb_api_analytics_tags' => '["GraphServices"]',
    'client_trace_id' => 'REPLACE_TRACE_ID',
];

$ch = curl_init();
curl_setopt($ch, CURLOPT_PROXY, "");
curl_setopt($ch, CURLOPT_NOPROXY, "*");
curl_setopt($ch, CURLOPT_HTTP_VERSION, CURL_HTTP_VERSION_2_0);
curl_setopt($ch, CURLOPT_IPRESOLVE, CURL_IPRESOLVE_V4);
curl_setopt($ch, CURLOPT_SSLVERSION, CURL_SSLVERSION_TLSv1_2);
curl_setopt($ch, CURLOPT_VERBOSE, false);
curl_setopt($ch, CURLOPT_ENCODING, "");
curl_setopt($ch, CURLOPT_SSL_VERIFYPEER, FALSE);
curl_setopt($ch, CURLOPT_SSL_VERIFYHOST, FALSE);
curl_setopt($ch, CURLOPT_RETURNTRANSFER, TRUE);
curl_setopt($ch, CURLOPT_FOLLOWLOCATION, TRUE);
curl_setopt($ch, CURLOPT_TIMEOUT, 90);
curl_setopt($ch, CURLOPT_CONNECTTIMEOUT, 30);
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
    'x-fb-device-group: 3543',
    'x-tigon-is-retry: False',
    'priority: u=3,i',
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

echo $response;
