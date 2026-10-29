with 
    source as (
        select 
            JobCandidateID
            , BusinessEntityID
            , Resume
            , ModifiedDate
            , _ingest_timestamp
        from {{ source('raw', 'raw_db_human_resources_job_candidate') }}
    )
    , final as (
        select
            cast(JobCandidateID as string) as job_candidate_id
            , cast(BusinessEntityID as string) as business_entity_id
            , cast(Resume as string) as resume
            , cast(ModifiedDate as timestamp) as modified_date
            , cast(_ingest_timestamp as timestamp) as _ingest_timestamp
        from source
    )

select
    *
from final
