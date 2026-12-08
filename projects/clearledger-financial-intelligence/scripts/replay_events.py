"""Preview synthetic events by default. --send explicitly connects to YOUR Fabric endpoint."""
import argparse,json,os,time
from pathlib import Path
p=argparse.ArgumentParser(description=__doc__);p.add_argument('--send',action='store_true');p.add_argument('--limit',type=int,default=30);p.add_argument('--interval',type=float,default=.5);a=p.parse_args()
if a.limit<1 or a.interval<0:p.error('limit must be positive and interval nonnegative')
rows=[json.loads(l) for l in (Path(__file__).resolve().parents[1]/'data/raw/payment_events.jsonl').read_text().splitlines()][:a.limit]
if not a.send:
    for row in rows:print(json.dumps(row))
    print('Preview only. No network connection was opened.')
else:
    from azure.eventhub import EventHubProducerClient,EventData
    # Store only in the current shell environment. Never commit credentials.
    conn=os.environ.get('FABRIC_EVENTHUB_CONNECTION_STRING');hub=os.environ.get('FABRIC_EVENTHUB_NAME')
    if not conn:raise SystemExit('Set FABRIC_EVENTHUB_CONNECTION_STRING in your environment first.')
    kwargs={'eventhub_name':hub} if hub else {}
    producer=EventHubProducerClient.from_connection_string(conn,**kwargs)
    with producer:
        for row in rows:
            batch=producer.create_batch();batch.add(EventData(json.dumps(row)));producer.send_batch(batch);time.sleep(a.interval)
    print('Sent',len(rows),'synthetic replay events. Event timestamps remain historical.')
