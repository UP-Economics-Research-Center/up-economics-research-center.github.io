/**
 * Private, standalone Google Apps Script. See docs/seminar-refresh-setup.md.
 * Never paste credentials into this file or deploy this project as a web app.
 */
const SEMINAR_WORKBOOK = '10-ZeGcNtUeQB5wXC0-f6FYuosoiduBeAyMvPtvR1KzI';
const SEMINAR_REPOSITORY = 'UP-Economics-Research-Center/up-economics-research-center.github.io';
const RETRY_DELAYS_MS = [5000, 15000];
const RETRY_WINDOW_MS = 2 * 60 * 1000;
const OUTAGE_ALERT_AFTER_MS = 90 * 60 * 1000;
const OUTAGE_ALERT_INTERVAL_MS = 24 * 60 * 60 * 1000;

class GitHubUnavailable extends Error {}

function base64Url_(value) {
  return Utilities.base64EncodeWebSafe(value).replace(/=+$/, '');
}

function githubPost_(operation, path, token, body, expectedStatus, retryUntil) {
  const options = {
    method: 'post',
    contentType: 'application/json',
    headers: {
      Authorization: 'Bearer ' + token,
      Accept: 'application/vnd.github+json',
      'X-GitHub-Api-Version': '2022-11-28',
    },
    payload: JSON.stringify(body),
    muteHttpExceptions: true,
    followRedirects: false,
  };

  for (let attempt = 0; ; attempt++) {
    let response;
    let failure;
    try {
      response = UrlFetchApp.fetch('https://api.github.com' + path, options);
    } catch (error) {
      // Classify the exception without copying its raw text into logs or notifications.
      if (!/address unavailable|timed? out|timeout|connection reset|dns error/i.test(String(error))) {
        throw new Error(operation + ': Apps Script could not make the request. Check UrlFetch access and quotas.');
      }
      failure = 'network request failed before receiving a response';
    }

    if (response) {
      const status = response.getResponseCode();
      if (status === expectedStatus) return response;
      if (status !== 408 && (status < 500 || status >= 600)) {
        throw new Error(operation + ': GitHub returned HTTP ' + status
          + '. Check the GitHub App installation, Actions permission and API limits.');
      }
      failure = 'GitHub returned HTTP ' + status;
    }

    const delay = RETRY_DELAYS_MS[attempt];
    if (delay === undefined || Date.now() + delay >= retryUntil) {
      throw new GitHubUnavailable(operation + ': ' + failure + '.');
    }
    console.warn(operation + ': ' + failure + '. Retrying in ' + delay / 1000 + ' seconds.');
    Utilities.sleep(delay);
  }
}

function githubAppToken_(properties, retryUntil) {
  const clientId = properties.getProperty('GITHUB_APP_CLIENT_ID');
  const installationId = properties.getProperty('GITHUB_APP_INSTALLATION_ID');
  const encodedKey = properties.getProperty('GITHUB_APP_PRIVATE_KEY_BASE64');
  if (!clientId || !installationId || !encodedKey) {
    throw new Error('Set GITHUB_APP_CLIENT_ID, GITHUB_APP_INSTALLATION_ID and '
      + 'GITHUB_APP_PRIVATE_KEY_BASE64 in the private Script Properties.');
  }
  if (!/^\d+$/.test(installationId)) throw new Error('Invalid GitHub App installation ID.');
  const keyBody = encodedKey.replace(/\s/g, '');
  if (!/^[A-Za-z0-9+/]+={0,2}$/.test(keyBody)) {
    throw new Error('Private key must be base64-encoded PKCS#8 DER; see the setup guide.');
  }
  const key = '-----BEGIN PRIVATE KEY-----\n' + keyBody.match(/.{1,64}/g).join('\n')
    + '\n-----END PRIVATE KEY-----';
  const now = Math.floor(Date.now() / 1000);
  const unsigned = base64Url_(JSON.stringify({ alg: 'RS256', typ: 'JWT' })) + '.'
    + base64Url_(JSON.stringify({ iat: now - 60, exp: now + 540, iss: clientId }));
  let signature;
  try {
    signature = Utilities.computeRsaSha256Signature(unsigned, key);
  } catch {
    throw new Error('Cannot sign with the private GitHub App key; check the PKCS#8 conversion.');
  }
  const jwt = unsigned + '.' + base64Url_(signature);
  const response = githubPost_('GitHub App token exchange',
    '/app/installations/' + installationId + '/access_tokens', jwt,
    { repositories: [SEMINAR_REPOSITORY.split('/')[1]], permissions: { actions: 'write' } },
    201, retryUntil);
  let installation;
  try {
    installation = JSON.parse(response.getContentText());
  } catch {
    throw new Error('GitHub App token exchange returned an invalid response.');
  }
  if (typeof installation?.token !== 'string' || !installation.token
      || installation.permissions?.actions !== 'write'
      || installation.repositories?.length !== 1
      || installation.repositories[0].full_name !== SEMINAR_REPOSITORY) {
    throw new Error('GitHub App token must grant Actions write access to the website repository only.');
  }
  // Mint a short-lived token on each request; never persist it or use a personal-token fallback.
  return installation.token;
}

function recordGitHubOutage_(properties, error) {
  const now = Date.now();
  let started = Number(properties.getProperty('GITHUB_OUTAGE_STARTED_AT'));
  if (!started) {
    started = now;
    properties.setProperty('GITHUB_OUTAGE_STARTED_AT', String(started));
  }
  const lastAlert = Number(properties.getProperty('GITHUB_OUTAGE_ALERTED_AT'));
  if (now - started >= OUTAGE_ALERT_AFTER_MS && now - lastAlert >= OUTAGE_ALERT_INTERVAL_MS) {
    properties.setProperty('GITHUB_OUTAGE_ALERTED_AT', String(now));
    throw new Error(error.message + ' Automatic requests have failed for at least 90 minutes. '
      + 'Check the latest successful Pages deployment and the age of the seminar feed in GitHub Actions.');
  }
  console.warn(error.message + ' The next trigger will try again. GitHub also has its own schedule.');
}

function requestSeminarRefresh(event) {
  const automatic = Boolean(event?.triggerUid);
  const properties = PropertiesService.getScriptProperties();
  const lock = LockService.getScriptLock();
  if (!lock.tryLock(1000)) {
    if (!automatic) throw new Error('A seminar refresh is in progress. Check GitHub Actions or try again shortly.');
    return;
  }
  try {
    // Coalesce a burst of cell edits; the timer also catches imports and API edits.
    const previous = Number(properties.getProperty('LAST_REQUESTED_AT') || 0);
    if (automatic && Date.now() - previous < 60000) return;
    const retryUntil = Date.now() + RETRY_WINDOW_MS;
    const token = githubAppToken_(properties, retryUntil);
    githubPost_('Seminar workflow dispatch',
      '/repos/' + SEMINAR_REPOSITORY + '/actions/workflows/pages.yml/dispatches',
      token, { ref: 'main' }, 204, retryUntil);
    properties.setProperty('LAST_REQUESTED_AT', String(Date.now()));
    properties.deleteProperty('GITHUB_OUTAGE_STARTED_AT');
    properties.deleteProperty('GITHUB_OUTAGE_ALERTED_AT');
    console.info('GitHub accepted the seminar refresh request. Check GitHub Actions for deployment status.');
  } catch (error) {
    if (!automatic || !(error instanceof GitHubUnavailable)) throw error;
    recordGitHubOutage_(properties, error);
  } finally {
    lock.releaseLock();
  }
}

function refreshSeminarsOnEdit(event) {
  if (event && event.range.getSheet().getName() === 'Archivo') requestSeminarRefresh(event);
}

function installSeminarRefresh() {
  // Verify access before installing triggers. Re-running setup replaces only ours.
  requestSeminarRefresh();
  const handlers = ['requestSeminarRefresh', 'refreshSeminarsOnEdit'];
  for (const trigger of ScriptApp.getProjectTriggers()) {
    if (handlers.includes(trigger.getHandlerFunction())) ScriptApp.deleteTrigger(trigger);
  }
  ScriptApp.newTrigger('refreshSeminarsOnEdit').forSpreadsheet(SEMINAR_WORKBOOK).onEdit().create();
  ScriptApp.newTrigger('requestSeminarRefresh').timeBased().everyMinutes(30).create();
}
