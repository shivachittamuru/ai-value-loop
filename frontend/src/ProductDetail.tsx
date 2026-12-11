import type {Capability} from './types';

export function ProductDetail({product}:{product:Capability}){
  return <div className="architecture-product-detail" key={product.id}><h3>{product.product}</h3>
    <p className="small">{product.contribution}</p>
    <div className="detail"><div className="eyebrow">Relevant evidence</div>{product.evidence_types.join(' · ')}</div>
    <div className="detail"><div className="eyebrow">Partner opportunity</div>{product.partner_opportunity}</div>
    <div className="detail"><div className="eyebrow">Prerequisites and limitations</div>{product.limitations}</div>
    <details><summary>Official documentation</summary><div className="technology-links">{product.documentation.map((url,index)=><a key={url} href={url} target="_blank" rel="noopener noreferrer">Microsoft Learn{product.documentation.length>1?` ${index+1}`:''} ↗</a>)}</div></details>
  </div>;
}
